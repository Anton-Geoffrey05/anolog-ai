
from pathlib import Path
import json
import re


class DocumentProcessor:
    def __init__(
        self,
        knowledge_base_dir: str = "data/knowledge_base/runbooks",
        output_dir: str = "data/knowledge_base/processed",
        chunk_size: int = 120,
        chunk_overlap: int = 25,
    ):
        self.knowledge_base_dir = Path(knowledge_base_dir)
        self.output_dir = Path(output_dir)
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

        if chunk_overlap >= chunk_size:
            raise ValueError("Chunk overlap must be smaller than chunk size")

        self.output_dir.mkdir(parents=True, exist_ok=True)

    @staticmethod
    def clean_text(text: str) -> str:
        text = text.replace("\r\n", "\n")
        text = re.sub(r"[ \t]+", " ", text)
        text = re.sub(r"\n{3,}", "\n\n", text)
        return text.strip()

    def chunk_text(self, text: str) -> list[str]:
        words = text.split()

        chunks = []
        start = 0

        while start < len(words):
            end = min(start + self.chunk_size, len(words))

            chunk = " ".join(words[start:end])
            chunks.append(chunk)

            if end == len(words):
                break

            start = end - self.chunk_overlap

        return chunks

    def process_documents(self) -> list[dict]:
        documents = sorted(
            self.knowledge_base_dir.glob("*.md")
        )

        if not documents:
            raise FileNotFoundError(
                f"No Markdown documents found in {self.knowledge_base_dir}"
            )

        all_chunks = []

        for document in documents:
            print(f"Processing: {document.name}")

            text = self.clean_text(
                document.read_text(encoding="utf-8")
            )

            chunks = self.chunk_text(text)

            for index, chunk in enumerate(chunks):
                all_chunks.append({
                    "chunk_id": f"{document.stem}_{index:04d}",
                    "source": document.name,
                    "chunk_index": index,
                    "content": chunk,
                })

        output_path = self.output_dir / "document_chunks.json"

        output_path.write_text(
            json.dumps(all_chunks, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )

        print(f"\nDocuments processed: {len(documents)}")
        print(f"Total chunks generated: {len(all_chunks)}")
        print(f"Output saved: {output_path}")

        return all_chunks
