
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from backend.app.services.document_processor import DocumentProcessor


def main():
    processor = DocumentProcessor()
    chunks = processor.process_documents()

    print("\nCHUNK PREVIEW")
    print("=" * 60)

    for chunk in chunks[:3]:
        print(f"\nID: {chunk['chunk_id']}")
        print(f"Source: {chunk['source']}")
        print(f"Content: {chunk['content'][:250]}...")


if __name__ == "__main__":
    main()
