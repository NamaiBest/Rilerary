"""
Rile Chat — Multi-backend AI integration for persona-based conversations.

Supports three LLM backends:
  - ``"gemini"`` — Google Gemini  (requires ``pip install rilerary[gemini]``)
  - ``"openai"`` — OpenAI         (requires ``pip install rilerary[openai]``)
  - ``"ollama"`` — Local Ollama   (free, no API key needed)

Optionally integrates a RAG engine (ChromaDB) so that remedy queries are
answered from a local vector store first, with the cloud LLM as a
fallback for general questions.
"""

import json
import re
from pathlib import Path
from typing import Dict, List, Optional, Union

from .loader import load_persona
from .utils import build_system_prompt

# Try to import google.generativeai, but don't fail if not installed
try:
    import google.generativeai as genai
    GEMINI_AVAILABLE = True
except ImportError:
    GEMINI_AVAILABLE = False
    genai = None

VALID_BACKENDS = ("gemini", "openai", "ollama")


class Rile:
    """
    Main class for chatting with Rile personas using AI.

    Supports Gemini, OpenAI, and Ollama backends, with optional RAG
    (Retrieval-Augmented Generation) for remedy datasets.

    Example (Gemini — original behaviour)::

        from rilerary import Rile
        riley = Rile(api_key="your-gemini-key")
        riley.use_persona("chef_rile")
        print(riley.chat("How do I make pasta?"))

    Example (OpenAI + RAG)::

        from rilerary import Rile
        riley = Rile(api_key="sk-...", backend="openai")
        riley.enable_rag("raw_data/merged_dataset.json", persist_dir="./vectorstore")
        print(riley.chat("home remedy for sore throat"))  # uses RAG → Ollama → OpenAI

    Example (Ollama only — free, no key)::

        from rilerary import Rile
        riley = Rile(backend="ollama", ollama_model="phi3:mini")
        riley.use_persona("knowledge_rile")
        print(riley.chat("what is photosynthesis?"))
    """

    def __init__(
        self,
        api_key: str = "",
        model: str = "",
        backend: str = "gemini",
        plain_text_mode: bool = False,
        ollama_host: str = "http://localhost:11434",
        ollama_model: str = "phi3:mini",
    ):
        """
        Initialize Rile with an LLM backend.

        Args:
            api_key: API key for Gemini or OpenAI.  Not needed for Ollama.
            model: Model name override.  Defaults depend on backend.
            backend: ``"gemini"`` | ``"openai"`` | ``"ollama"``.
            plain_text_mode: Strip markdown from responses.
            ollama_host: Ollama server URL (only for ``"ollama"`` backend).
            ollama_model: Ollama model name (only for ``"ollama"`` backend).
        """
        backend = backend.lower()
        if backend not in VALID_BACKENDS:
            raise ValueError(f"backend must be one of {VALID_BACKENDS}, got {backend!r}")

        self._backend = backend
        self._api_key = api_key
        self._plain_text_mode = plain_text_mode
        self._persona_name: Optional[str] = None
        self._persona_data: Optional[Dict] = None
        self._system_prompt: str = ""
        self._history: List[Dict[str, str]] = []
        self._chat_session = None

        # RAG support (opt-in)
        self._rag = None
        self._rag_threshold: float = 1.0
        self._rag_top_k: int = 5

        # Ollama settings
        self._ollama_host = ollama_host
        self._ollama_model = ollama_model

        # Backend-specific setup
        if backend == "gemini":
            if not GEMINI_AVAILABLE:
                raise ImportError(
                    "google-generativeai is required for Gemini backend. "
                    "Install it with: pip install rilerary[gemini]"
                )
            if not api_key:
                raise ValueError("api_key is required for Gemini backend.")
            self._model_name = model or "gemini-2.5-flash"
            genai.configure(api_key=api_key)
            self._model = genai.GenerativeModel(self._model_name)

        elif backend == "openai":
            self._model_name = model or "gpt-4o-mini"
            if not api_key:
                raise ValueError("api_key is required for OpenAI backend.")
            self._model = None  # calls go through inference module

        elif backend == "ollama":
            self._model_name = model or ollama_model
            self._model = None  # calls go through inference module
    
    def _strip_markdown(self, text: str) -> str:
        """
        Strip markdown formatting from text for plain text output.
        
        Removes: **bold**, *italic*, # headers, ``` code blocks, etc.
        """
        # Remove code blocks
        text = re.sub(r'```[\s\S]*?```', lambda m: m.group().replace('```', '').strip(), text)
        # Remove inline code
        text = re.sub(r'`([^`]+)`', r'\1', text)
        # Remove bold
        text = re.sub(r'\*\*([^*]+)\*\*', r'\1', text)
        # Remove italic
        text = re.sub(r'\*([^*]+)\*', r'\1', text)
        # Remove headers
        text = re.sub(r'^#+\s*', '', text, flags=re.MULTILINE)
        # Remove bullet points markers but keep content
        text = re.sub(r'^[\*\-]\s+', '• ', text, flags=re.MULTILINE)
        # Remove numbered list formatting
        text = re.sub(r'^\d+\.\s+', '', text, flags=re.MULTILINE)
        # Remove links but keep text
        text = re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', text)
        
        return text.strip()
    
    def use_persona(self, persona_name: str) -> "Rile":
        """
        Set the persona to use for conversations.
        
        Args:
            persona_name: Name of the persona (e.g., 'chef_rile', 'tech_rile')
            
        Returns:
            Self for method chaining
        """
        self._persona_name = persona_name
        self._persona_data = load_persona(persona_name)
        self._system_prompt = build_system_prompt(self._persona_data)
        self._chat_session = None  # Reset chat session for new persona
        return self
    
    def _get_chat_session(self):
        """Get or create a chat session with conversation history."""
        if self._chat_session is None:
            # Build conversation history for Gemini
            gemini_history = []
            for entry in self._history:
                gemini_history.append({
                    "role": "user",
                    "parts": [entry["question"]]
                })
                gemini_history.append({
                    "role": "model", 
                    "parts": [entry["answer"]]
                })
            
            self._chat_session = self._model.start_chat(history=gemini_history)
        
        return self._chat_session
    
    def chat(self, text: str, image: Optional[str] = None) -> str:
        """
        Send a message and get a response from the persona.

        When RAG is enabled, remedy queries are first checked against the
        local vector store.  If a strong match is found, Ollama is tried
        first (free), then the configured cloud backend.

        Args:
            text: Your question or message
            image: Optional path to an image file (Gemini only)

        Returns:
            The persona's response

        Raises:
            ValueError: If no persona has been set
        """
        if self._persona_data is None:
            raise ValueError(
                "No persona set. Call use_persona() first. "
                "Example: rile.use_persona('chef_rile')"
            )

        # ----------------------------------------------------------
        # RAG retrieval (if enabled)
        # ----------------------------------------------------------
        rag_context = ""
        is_relevant = False
        if self._rag is not None:
            from .inference import is_remedy_query
            if is_remedy_query(text):
                rag_context, is_relevant = self._rag.retrieve_context(
                    text,
                    top_k=self._rag_top_k,
                    threshold=self._rag_threshold,
                )

        # Build prompt
        extra_context = ""
        if rag_context:
            extra_context = (
                "Retrieved remedy context (use only information that is "
                "directly relevant):\n" + rag_context
            )
        full_prompt = f"{self._system_prompt}"
        if extra_context:
            full_prompt += f"\n\n{extra_context}"
        full_prompt += f"\n\nUser: {text}"

        answer: Optional[str] = None
        source = self._backend

        # ----------------------------------------------------------
        # If RAG found a strong match, try Ollama first (free/local)
        # ----------------------------------------------------------
        if is_relevant and self._backend != "ollama":
            try:
                from .inference import answer_with_ollama
                answer = answer_with_ollama(
                    full_prompt,
                    model=self._ollama_model,
                    host=self._ollama_host,
                )
                if answer:
                    source = "ollama"
            except Exception:
                pass  # fall through to cloud backend

        # ----------------------------------------------------------
        # Cloud / primary backend
        # ----------------------------------------------------------
        if answer is None:
            answer = self._call_backend(text, full_prompt, image)
            source = self._backend

        if answer is None:
            answer = (
                "Sorry, I could not generate an answer right now. "
                "Please try again later."
            )
            source = "none"

        # Apply plain text mode if enabled
        if self._plain_text_mode:
            answer = self._strip_markdown(answer)

        # Store in history
        self._history.append({
            "question": text,
            "answer": answer,
            "source": source,
            "image": image if image else None,
        })

        # Reset chat session so next call includes updated history
        self._chat_session = None

        return answer

    # ------------------------------------------------------------------
    # RAG helpers
    # ------------------------------------------------------------------
    def enable_rag(
        self,
        dataset_path: str,
        persist_dir: str = "./vectorstore",
        threshold: float = 1.0,
        top_k: int = 5,
        embedding_model: str = "all-MiniLM-L6-v2",
    ) -> "Rile":
        """Enable RAG-based retrieval over a remedy dataset.

        Indexes the dataset into a ChromaDB vector store the first time,
        then reuses the persisted store on subsequent runs.

        Args:
            dataset_path: Path to a JSON file with remedy records.
            persist_dir: Directory for the ChromaDB vector store.
            threshold: L2 distance threshold (≤ value → "relevant").
            top_k: Number of nearest neighbours to retrieve.
            embedding_model: Sentence-transformer model name.

        Returns:
            Self for method chaining.
        """
        from .rag import RAGEngine

        self._rag = RAGEngine(
            persist_dir=persist_dir,
            embedding_model=embedding_model,
        )
        self._rag_threshold = threshold
        self._rag_top_k = top_k

        if self._rag.count() == 0:
            n = self._rag.index_dataset(dataset_path)
            print(f"[rilerary] Indexed {n} records into vector store.")
        else:
            print(f"[rilerary] Vector store ready — {self._rag.count()} records.")

        return self

    @property
    def rag(self):
        """Access the underlying RAGEngine (or ``None`` if not enabled)."""
        return self._rag

    # ------------------------------------------------------------------
    # Backend dispatcher
    # ------------------------------------------------------------------
    def _call_backend(
        self,
        text: str,
        full_prompt: str,
        image: Optional[str] = None,
    ) -> Optional[str]:
        """Route the generation call to the configured backend."""
        if self._backend == "gemini":
            return self._call_gemini(text, full_prompt, image)
        elif self._backend == "openai":
            return self._call_openai(full_prompt)
        elif self._backend == "ollama":
            return self._call_ollama(full_prompt)
        return None

    def _call_gemini(
        self, text: str, full_prompt: str, image: Optional[str] = None,
    ) -> Optional[str]:
        content_parts = [full_prompt]
        if image:
            import PIL.Image
            content_parts = [full_prompt, PIL.Image.open(image)]

        if self._history and not image:
            chat = self._get_chat_session()
            response = chat.send_message(text)
        else:
            response = self._model.generate_content(content_parts)

        return response.text if response.text else None

    def _call_openai(self, full_prompt: str) -> Optional[str]:
        from .inference import answer_with_openai
        return answer_with_openai(
            full_prompt,
            api_key=self._api_key,
            model=self._model_name,
        )

    def _call_ollama(self, full_prompt: str) -> Optional[str]:
        from .inference import answer_with_ollama
        return answer_with_ollama(
            full_prompt,
            model=self._model_name,
            host=self._ollama_host,
        )
    
    def auto_persona(self, question: str) -> str:
        """
        Automatically select the best persona based on the question.
        
        Uses AI to analyze the question and choose the most appropriate persona.
        
        Args:
            question: The question to analyze
            
        Returns:
            Name of the selected persona
        """
        from .loader import get_available_personas, get_persona_info
        
        # Get all available personas with their descriptions
        personas = get_available_personas()
        persona_descriptions = []
        for p in personas:
            info = get_persona_info(p)
            persona_descriptions.append(f"- {p}: {info['description']}")
        
        persona_list = "\n".join(persona_descriptions)
        
        # Ask AI to select the best persona
        selection_prompt = f"""Based on the following question, select the most appropriate persona from this list.
        
Available personas:
{persona_list}

Question: "{question}"

Respond with ONLY the persona name (e.g., 'chef_rile' or 'tech_rile'). No explanation, just the name."""

        response = self._model.generate_content(selection_prompt)
        selected = response.text.strip().lower().replace("'", "").replace('"', '')
        
        # Validate the selection
        if selected not in personas:
            # Default to knowledge_rile if invalid selection
            selected = "knowledge_rile"
        
        return selected
    
    def auto_chat(self, text: str, image: Optional[str] = None) -> str:
        """
        Automatically select the best persona and respond to the question.
        
        Combines auto_persona() and chat() into a single call.
        
        Args:
            text: Your question or message
            image: Optional path to an image file for visual analysis
            
        Returns:
            The persona's response
        """
        selected_persona = self.auto_persona(text)
        self.use_persona(selected_persona)
        return self.chat(text, image=image)
    
    @property
    def history(self) -> List[Dict[str, str]]:
        """
        Get the conversation history.
        
        Returns:
            List of dictionaries with 'question' and 'answer' keys
        """
        return self._history.copy()
    
    @property
    def persona(self) -> Optional[Dict]:
        """Get the current persona data."""
        return self._persona_data
    
    @property
    def persona_name(self) -> Optional[str]:
        """Get the current persona name."""
        return self._persona_name
    
    def clear_history(self) -> "Rile":
        """
        Clear the conversation history.
        
        Returns:
            Self for method chaining
        """
        self._history = []
        self._chat_session = None
        return self
    
    def save_history(self, filepath: str) -> None:
        """
        Save conversation history to a JSON file.
        
        Args:
            filepath: Path to save the history file
        """
        data = {
            "persona": self._persona_name,
            "history": self._history
        }
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
    
    def load_history(self, filepath: str) -> "Rile":
        """
        Load conversation history from a JSON file.
        
        Args:
            filepath: Path to the history file
            
        Returns:
            Self for method chaining
        """
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        # Load persona if specified in history file
        if data.get("persona") and data["persona"] != self._persona_name:
            self.use_persona(data["persona"])
        
        self._history = data.get("history", [])
        self._chat_session = None  # Reset to rebuild with loaded history
        
        return self
    
    def __repr__(self) -> str:
        persona_info = self._persona_name or "None"
        return f"Riley(persona={persona_info}, history_length={len(self._history)})"
