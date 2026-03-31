# Rilerary 🤖

A Python library for managing Rile AI personas with built-in RAG (Retrieval-Augmented Generation) and multi-backend LLM support, focused on Sustainable Development Goals (SDGs) for responsible, sustainable AI.

## Features

- 🎭 **Multiple Personas**: Chef, Teacher, Finance, Tech, Motivation, Sustainability, Knowledge, Locket Visual Assistant, and more
- 🔎 **RAG Engine**: ChromaDB-powered vector store with sentence-transformer embeddings for grounded, hallucination-resistant responses
- 🤖 **Multi-Backend LLM**: Supports Gemini, OpenAI, and Ollama (local inference) — switch with a single parameter
- 🌱 **Local-First**: Run entirely offline with Ollama — no API keys, no cloud dependency, no cost
- 📦 **Easy to Use**: Simple API for loading personas and chatting
- 🔧 **Flexible**: Use built-in personas or add your own
- 📝 **Well-Structured**: JSON-based persona definitions with rich metadata

## Installation

```bash
pip install rilerary
```

Install with extras for your backend:

```bash
# Gemini (Google AI)
pip install rilerary[gemini]

# OpenAI
pip install rilerary[openai]

# RAG support (ChromaDB + sentence-transformers)
pip install rilerary[rag]

# Everything
pip install rilerary[all]
```

Or install from source:

```bash
git clone https://github.com/NamaiBest/rilerary.git
cd rilerary
pip install -e ".[all]"
```

## Quick Start

### Chat with Ollama (Local — No API Key Needed)

```python
from rilerary import Rile

# Use Ollama for free, private, local inference
rile = Rile(backend="ollama", model="llama3.1:8b")

rile.use_persona("chef_rile")
response = rile.chat("What's a healthy dinner recipe?")
print(response)
```

### Chat with Gemini AI

```python
from rilerary import Rile

rile = Rile(api_key="your-gemini-api-key")  # default backend is gemini

rile.use_persona("chef_rile")
response = rile.chat("How do I make pasta?")
print(response)
```

### Chat with OpenAI

```python
from rilerary import Rile

rile = Rile(backend="openai", api_key="your-openai-api-key")

rile.use_persona("tech_rile")
response = rile.chat("Explain Docker containers")
print(response)
```

### Enable RAG (Retrieval-Augmented Generation)

```python
from rilerary import Rile

rile = Rile(backend="ollama", model="llama3.1:8b")

# Load your domain data and enable RAG
rile.enable_rag(
    data_path="path/to/your_data.json",
    persist_dir="./vectorstore"
)

# Queries are now grounded in your data
response = rile.chat("What's a good remedy for a sore throat?")
print(response)
```

### Auto-Select Persona

```python
rile = Rile(backend="ollama", model="llama3.1:8b")

# Automatically picks the best persona for the query
response = rile.auto_chat("What's the best investment strategy?")
# → Automatically uses finance_rile
```

### Chat with an Image

```python
rile = Rile(api_key="your-gemini-api-key")
rile.use_persona("locket_visual_assistant")
response = rile.chat("What's in this picture?", image="/path/to/image.jpg")
```

### Use RAG Engine Directly

```python
from rilerary import RAGEngine

rag = RAGEngine(persist_dir="./vectorstore")
rag.index_from_json("data/remedies.json")

results = rag.query("headache remedy", top_k=5)
for doc, meta, dist in zip(results["documents"], results["metadatas"], results["distances"]):
    print(f"[{dist:.3f}] {meta['problem']}: {doc[:100]}...")
```

### Load Personas Directly

```python
from rilerary import load_persona, get_available_personas

personas = get_available_personas()
print(f"Available personas: {personas}")

chef = load_persona("chef_rile")
print(f"Persona: {chef['persona_name']}")
```

## Available Personas

| Persona | Emoji | Focus | SDG Alignment |
|---------|-------|-------|---------------|
| **Chef Rile** | 👨‍🍳 | Cooking, recipes, nutrition | SDG 2, 3 |
| **Teacher Rile** | 👨‍🏫 | Education, learning strategies | SDG 4 |
| **Finance Rile** | 💰 | Personal finance, investing | SDG 1, 8 |
| **Tech Rile** | 💻 | Technology, programming | SDG 9 |
| **Motivation Rile** | 💪 | Personal development | SDG 3 |
| **Sustainability Rile** | 🌱 | Environmental awareness | SDG 12, 13 |
| **Knowledge Rile** | 📚 | General knowledge, research | SDG 4 |
| **Locket Visual Assistant** | 👁️ | Visual analysis (AI Locket) | SDG 3, 9 |

## Backends

| Backend | Model Examples | API Key? | Local? |
|---------|---------------|----------|--------|
| `ollama` | `llama3.1:8b`, `phi3:mini`, `mistral` | No | Yes |
| `gemini` | `gemini-2.5-flash` (default) | Yes | No |
| `openai` | `gpt-4o-mini` (default) | Yes | No |

## Advanced Usage

### Using PersonaLoader Class

```python
from rilerary import PersonaLoader

loader = PersonaLoader()
all_personas = loader.get_all()

info = loader.get_persona_info("tech_rile")
print(f"{info['emoji']} {info['name']}: {info['description']}")
```

### Building System Prompts

```python
from rilerary import load_persona
from rilerary.utils import build_system_prompt

persona = load_persona("motivation_rile")
system_prompt = build_system_prompt(
    persona,
    additional_context="Focus on helping with morning routines."
)
```

### Using Custom Persona Directory

```python
from rilerary import PersonaLoader

loader = PersonaLoader(custom_persona_dir="/path/to/your/personas")
custom_persona = loader.load("my_custom_persona")
```

### Inference Functions (Low-Level)

```python
from rilerary import answer_with_ollama, answer_with_openai, is_remedy_query

# Check if a query matches the remedy domain
is_match = is_remedy_query("sore throat remedy")  # True

# Direct Ollama call
response = answer_with_ollama("What helps a headache?", context="...", model="llama3.1:8b")

# Direct OpenAI call
response = answer_with_openai("Explain photosynthesis", api_key="sk-...")
```

## Persona Structure

Each persona is defined in a JSON file:

```json
{
  "persona_name": "Chef Rile",
  "description": "Expert cooking assistant",
  "tone": "Enthusiastic and knowledgeable",
  "greeting": "Ready to cook!",
  "emoji": "👨‍🍳",
  "specialties": ["Cooking", "Recipes", "Nutrition"],
  "prompt_template": "System instructions...",
  "response_style": "Be friendly and practical...",
  "rubric": {
    "core_principles": {},
    "response_guidelines": {}
  }
}
```

## Creating Custom Personas

1. Create a JSON file following the structure above
2. Place it in a directory
3. Load it with `PersonaLoader`:

```python
from rilerary import PersonaLoader
loader = PersonaLoader(custom_persona_dir="./my_personas")
my_persona = loader.load("my_persona_name")
```

## API Reference

### Classes

- **`Rile`** — Main chat interface
  - `Rile(backend="gemini"|"openai"|"ollama", api_key=..., model=...)`
  - `.use_persona(name)` — Select a persona
  - `.chat(message, image=None)` — Send a message
  - `.auto_chat(message)` — Auto-select persona and chat
  - `.enable_rag(data_path, persist_dir)` — Enable RAG grounding
- **`RAGEngine`** — Vector store for retrieval
  - `RAGEngine(persist_dir=...)` 
  - `.index_from_json(path)` — Index a JSON dataset
  - `.query(text, top_k=5)` — Retrieve similar documents
- **`PersonaLoader`** — Persona management
  - `.load(name)` / `.get_available()` / `.get_all()` / `.get_persona_info(name)`

### Functions

- `load_persona(name)` — Load a persona by name
- `get_available_personas()` — List all available personas
- `get_persona_info(name)` — Get basic persona info
- `is_remedy_query(text)` — Check if text matches remedy domain
- `answer_with_ollama(query, context, model)` — Local inference
- `answer_with_openai(query, api_key, context)` — OpenAI inference
- `answer_with_gemini(query, api_key, context)` — Gemini inference
- `load_api_key(path)` — Load API key from file

### Utility Functions

- `build_system_prompt(persona_data, additional_context)` — Build system prompt
- `get_prompt_template(persona_data)` — Extract prompt template
- `get_specialties(persona_data)` — Get persona specialties
- `validate_persona(persona_data)` — Validate persona structure

## Requirements

- Python >= 3.8
- `requests` (always installed)
- `chromadb`, `sentence-transformers` (for RAG — install with `[rag]`)
- `google-generativeai` (for Gemini — install with `[gemini]`)
- `openai` (for OpenAI — install with `[openai]`)
- [Ollama](https://ollama.com) installed locally (for local inference)

## License

MIT License — see LICENSE file for details.

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.
