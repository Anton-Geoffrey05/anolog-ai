
import json
import re
from pathlib import Path

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


class KnowledgeRetriever:
    def __init__(
        self,
        chunks_path: str = "data/knowledge_base/processed/document_chunks.json",
    ):
        self.chunks_path = Path(chunks_path)

        self.chunks = []
        self.vectorizer = None
        self.document_vectors = None

        self._load_and_index()

    def _load_and_index(self):
        if not self.chunks_path.exists():
            raise FileNotFoundError(
                f"Chunk file not found: {self.chunks_path}"
            )

        with self.chunks_path.open("r", encoding="utf-8") as file:
            self.chunks = json.load(file)

        if not self.chunks:
            raise ValueError("Knowledge base contains no chunks")

        documents = [
            chunk["content"]
            for chunk in self.chunks
        ]

        self.vectorizer = TfidfVectorizer(
            lowercase=True,
            stop_words="english",
            ngram_range=(1, 2),
            max_features=10000,
            sublinear_tf=True,
        )

        self.document_vectors = self.vectorizer.fit_transform(documents)

        print(f"Loaded {len(self.chunks)} knowledge chunks")
        print("TF-IDF index successfully created")


    @staticmethod
    def _section_bonus(
        query: str,
        content: str,
        source: str
    ) -> float:
        query = query.lower()
        content = content.lower()
        source = source.lower()

        bonus = 0.0

        # Document relevance: avoid rewarding unrelated runbooks.
        if "qemu-img" in query or "disk" in query or "image cache" in query:
            if "nova_image_cache" not in source:
                return 0.0

        elif "token" in query or "503" in query or "identity" in query:
            if "identity_token_validation" not in source:
                return 0.0

        # Query intent.
        if any(word in query for word in ["why", "cause", "reason"]):
            preferred_sections = [
                "possible causes",
                "overview",
            ]

        elif any(word in query for word in [
            "how", "troubleshoot", "investigate", "check"
        ]):
            preferred_sections = [
                "investigation procedure",
                "investigation steps",
                "possible causes",
            ]

        elif any(word in query for word in [
            "resolve", "fix", "solution", "recommend"
        ]):
            preferred_sections = [
                "recommended resolution",
            ]

        elif any(word in query for word in [
            "verify", "verification", "confirm"
        ]):
            preferred_sections = ["verification"]

        else:
            preferred_sections = ["overview"]

        for section in preferred_sections:
            if section in content:
                bonus += 0.08

        return bonus
    def search(self, query: str, top_k: int = 3) -> list[dict]:
        if not query or not query.strip():
            raise ValueError("Search query cannot be empty")

        if top_k < 1:
            raise ValueError("top_k must be at least 1")

        query_vector = self.vectorizer.transform([query])

        cosine_scores = cosine_similarity(
            query_vector,
            self.document_vectors
        ).flatten()

        results = []

        for index, chunk in enumerate(self.chunks):
            content = chunk["content"]

            section_bonus = self._section_bonus(
                 query,
                 content,
                 chunk["source"]
        )

            final_score = float(cosine_scores[index] + section_bonus)

            results.append({
                "chunk_id": chunk["chunk_id"],
                "source": chunk["source"],
                "content": content,
                "cosine_similarity": float(cosine_scores[index]),
                "section_bonus": section_bonus,
                "ranking_score": final_score,
            })

        results.sort(
            key=lambda item: item["ranking_score"],
            reverse=True
        )

        return results[:top_k]
