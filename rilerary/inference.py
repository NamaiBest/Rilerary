"""
Inference backends — Ollama (local), OpenAI, and Gemini helpers.

Each function takes a prompt string and returns the generated text or
``None`` on failure.  The Rile class calls these automatically based on
the chosen backend.
"""

import json
import re
from pathlib import Path
from typing import Dict, List, Optional

import requests

# ---------------------------------------------------------------------------
# Keyword-based remedy detection
# ---------------------------------------------------------------------------
REMEDY_KEYWORDS = {
    "home remedy", "remedy", "natural cure", "ayurveda", "herbal",
    "ginger", "turmeric", "honey", "cough", "sore throat", "cold",
    "acidity", "indigestion", "headache", "fever", "sinus",
}


def is_remedy_query(query: str) -> bool:
    """Return ``True`` if the query looks like a home-remedy question."""
    q = query.lower()
    return any(k in q for k in REMEDY_KEYWORDS)


# ---------------------------------------------------------------------------
# Ollama (local / free)
# ---------------------------------------------------------------------------
def answer_with_ollama(
    prompt: str,
    model: str = "phi3:mini",
    host: str = "http://localhost:11434",
    timeout: int = 30,
) -> Optional[str]:
    """Generate a response using a local Ollama model."""
    url = f"{host}/api/generate"
    resp = requests.post(
        url,
        json={"model": model, "prompt": prompt},
        timeout=timeout,
        stream=True,
    )
    resp.raise_for_status()
    text_chunks: List[str] = []
    for line in resp.iter_lines():
        if not line:
            continue
        chunk = line.decode("utf-8")
        if chunk.strip() == "{}":
            continue
        try:
            payload = json.loads(chunk)
        except Exception:
            continue
        if "response" in payload:
            text_chunks.append(payload["response"])
    joined = "".join(text_chunks).strip()
    return joined or None


# ---------------------------------------------------------------------------
# OpenAI
# ---------------------------------------------------------------------------
def answer_with_openai(
    prompt: str,
    api_key: str,
    model: str = "gpt-4o-mini",
) -> Optional[str]:
    """Generate a response using the OpenAI API."""
    try:
        from openai import OpenAI
    except ImportError:
        raise ImportError(
            "openai is required for OpenAI backend. "
            "Install with: pip install rilerary[openai]"
        )

    client = OpenAI(api_key=api_key)
    response = client.chat.completions.create(
        model=model,
        messages=[{"role": "user", "content": prompt}],
        temperature=0.3,
    )
    text = response.choices[0].message.content
    return text.strip() if text else None


# ---------------------------------------------------------------------------
# Gemini
# ---------------------------------------------------------------------------
def answer_with_gemini(
    prompt: str,
    api_key: str,
    model: str = "gemini-2.5-flash",
) -> Optional[str]:
    """Generate a response using the Google Gemini API."""
    try:
        import google.generativeai as genai
    except ImportError:
        raise ImportError(
            "google-generativeai is required for Gemini backend. "
            "Install with: pip install rilerary[gemini]"
        )

    genai.configure(api_key=api_key)
    gen_model = genai.GenerativeModel(model)
    response = gen_model.generate_content(prompt)
    return (response.text or "").strip()


# ---------------------------------------------------------------------------
# Helper: read API key from a file path
# ---------------------------------------------------------------------------
def load_api_key(path: str) -> str:
    """Read an API key from a file, skipping comment lines."""
    lines = Path(path).read_text(encoding="utf-8").splitlines()
    for line in lines:
        stripped = line.strip()
        if stripped and not stripped.startswith("#"):
            return stripped
    raise ValueError(f"API key file is empty or only contains comments: {path}")
