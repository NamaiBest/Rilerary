"""
Rilerary - A Python library for Riley persona management and RAG-powered chat
"""

from .loader import PersonaLoader, load_persona, get_available_personas, get_persona_info
from .utils import format_response, build_system_prompt
from .chat import Rile
from .rag import RAGEngine
from .inference import (
    is_remedy_query,
    answer_with_ollama,
    answer_with_openai,
    answer_with_gemini,
    load_api_key,
)

__version__ = "0.3.0"
__author__ = "Namai Chandra"
__all__ = [
    "Rile",
    "RAGEngine",
    "PersonaLoader",
    "load_persona",
    "get_available_personas",
    "get_persona_info",
    "format_response",
    "build_system_prompt",
    "is_remedy_query",
    "answer_with_ollama",
    "answer_with_openai",
    "answer_with_gemini",
    "load_api_key",
]
