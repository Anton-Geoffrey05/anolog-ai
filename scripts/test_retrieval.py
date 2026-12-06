
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from backend.app.services.retrieval_engine import KnowledgeRetriever


def main():
    retriever = KnowledgeRetriever()

    queries = [
        "Why did qemu-img fail to inspect the VM disk?",
        "How do I troubleshoot HTTP 503 token validation errors?",
        "What should I check when Nova image cache reports an unknown base file?",
    ]

    for query in queries:
        print("\n" + "=" * 75)
        print("QUERY:", query)
        print("=" * 75)

        results = retriever.search(query, top_k=3)

        for rank, result in enumerate(results, start=1):
            print(f"\nRank: {rank}")
            print(f"Source: {result['source']}")
            print(f"Chunk: {result['chunk_id']}")

            print(f"Cosine Similarity: {result['cosine_similarity']:.4f}")
            print(f"Section Bonus: {result['section_bonus']:.2f}")
            print(f"Ranking Score: {result['ranking_score']:.4f}")
            print(f"Content: {result['content'][:300]}")


if __name__ == "__main__":
    main()
