"""
RAG Engine — ChromaDB vector store for remedy retrieval.

Embeds remedy records using sentence-transformers and stores them in a
persistent ChromaDB collection.  At query time, returns the top-k most
similar records along with a relevance score so the caller can decide
whether to answer locally (Ollama) or fall back to a cloud LLM.
"""

import json
from pathlib import Path
from typing import Dict, List, Optional, Tuple

COLLECTION_NAME = "remedies"
EMBEDDING_MODEL = "all-MiniLM-L6-v2"
RELEVANCE_THRESHOLD = 1.0  # L2 distance — lower is better; ≤1.0 = "good match"


def _build_document(row: dict) -> str:
    """Concatenate meaningful fields into a single searchable document."""
    parts = []
    for key in ("problem", "symptoms", "possible_causes", "remedy",
                "ingredients", "preparation"):
        val = str(row.get(key, "")).strip()
        if val:
            parts.append(f"{key}: {val}")
    return "\n".join(parts)


def _build_metadata(row: dict) -> dict:
    """Extract lightweight metadata stored alongside each vector."""
    return {
        "id": str(row.get("id", "")),
        "problem": str(row.get("problem", ""))[:200],
        "source": str(row.get("source", "")),
        "traditional_system": str(row.get("traditional_system", "")),
        "severity_level": str(row.get("severity_level", "")),
        "doctor_consult": str(row.get("doctor_consult", False)),
        "completeness_score": float(row.get("completeness_score", 0)),
    }


class RAGEngine:
    """Thin wrapper around ChromaDB for remedy retrieval.

    Example::

        from rilerary.rag import RAGEngine

        rag = RAGEngine(persist_dir="./vectorstore")
        rag.index_dataset("raw_data/merged_dataset.json")

        context, relevant = rag.retrieve_context("sore throat remedy")
        print(relevant)  # True
    """

    def __init__(
        self,
        persist_dir: str = "./vectorstore",
        collection_name: str = COLLECTION_NAME,
        embedding_model: str = EMBEDDING_MODEL,
    ):
        self.persist_dir = Path(persist_dir)
        self.collection_name = collection_name
        self.embedding_model = embedding_model

        self._ef: Optional[object] = None
        self._client = None
        self._collection = None

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------
    def _get_ef(self):
        if self._ef is None:
            from chromadb.utils.embedding_functions import (
                SentenceTransformerEmbeddingFunction,
            )
            self._ef = SentenceTransformerEmbeddingFunction(
                model_name=self.embedding_model,
            )
        return self._ef

    def _get_client(self):
        if self._client is None:
            import chromadb
            from chromadb.config import Settings

            self.persist_dir.mkdir(parents=True, exist_ok=True)
            self._client = chromadb.PersistentClient(
                path=str(self.persist_dir),
                settings=Settings(anonymized_telemetry=False),
            )
        return self._client

    def _get_collection(self):
        if self._collection is None:
            client = self._get_client()
            self._collection = client.get_or_create_collection(
                name=self.collection_name,
                embedding_function=self._get_ef(),
                metadata={"hnsw:space": "l2"},
            )
        return self._collection

    # ------------------------------------------------------------------
    # Indexing
    # ------------------------------------------------------------------
    def index_dataset(
        self,
        dataset_path: str,
        batch_size: int = 128,
    ) -> int:
        """Read a JSON dataset and upsert all records into ChromaDB.

        Args:
            dataset_path: Path to a JSON file with remedy records.
            batch_size: Batch size for upserting.

        Returns:
            Number of records indexed.
        """
        data = json.loads(Path(dataset_path).read_text(encoding="utf-8"))
        rows = [r for r in data if isinstance(r, dict)]
        if not rows:
            return 0

        collection = self._get_collection()
        indexed = 0
        for start in range(0, len(rows), batch_size):
            batch = rows[start: start + batch_size]
            ids = [
                str(r.get("id", f"row_{start + i}"))
                for i, r in enumerate(batch)
            ]
            documents = [_build_document(r) for r in batch]
            metadatas = [_build_metadata(r) for r in batch]
            collection.upsert(ids=ids, documents=documents, metadatas=metadatas)
            indexed += len(batch)
        return indexed

    # ------------------------------------------------------------------
    # Retrieval
    # ------------------------------------------------------------------
    def query(
        self,
        text: str,
        top_k: int = 5,
    ) -> List[Tuple[Dict, float]]:
        """Return up to *top_k* results as ``(metadata, distance)`` pairs."""
        collection = self._get_collection()
        results = collection.query(
            query_texts=[text],
            n_results=top_k,
            include=["documents", "metadatas", "distances"],
        )

        hits: List[Tuple[Dict, float]] = []
        if not results or not results["ids"] or not results["ids"][0]:
            return hits

        for idx in range(len(results["ids"][0])):
            meta = results["metadatas"][0][idx] if results["metadatas"] else {}
            doc = results["documents"][0][idx] if results["documents"] else ""
            dist = results["distances"][0][idx] if results["distances"] else 999.0
            meta["_document"] = doc
            hits.append((meta, dist))
        return hits

    def retrieve_context(
        self,
        query_text: str,
        top_k: int = 3,
        threshold: float = RELEVANCE_THRESHOLD,
    ) -> Tuple[str, bool]:
        """High-level helper: returns ``(context_string, is_relevant)``.

        *is_relevant* is ``True`` when at least one hit is within *threshold*.
        """
        hits = self.query(query_text, top_k=top_k)
        if not hits:
            return "", False

        best_distance = hits[0][1]
        is_relevant = best_distance <= threshold

        blocks = []
        for i, (meta, dist) in enumerate(hits, 1):
            doc = meta.pop("_document", "")
            trimmed = " ".join(doc.split())[:600]
            blocks.append(f"[Match {i}  dist={dist:.3f}]\n{trimmed}")

        return "\n\n".join(blocks), is_relevant

    # ------------------------------------------------------------------
    # Utilities
    # ------------------------------------------------------------------
    def count(self) -> int:
        """Return the number of vectors currently stored."""
        return self._get_collection().count()

    def reset(self):
        """Delete and recreate the collection (for re-indexing)."""
        client = self._get_client()
        try:
            client.delete_collection(self.collection_name)
        except Exception:
            pass
        self._collection = None
