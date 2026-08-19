import os
from pathlib import Path


BASE_DIR = Path(
    __file__
).resolve().parents[2]

KNOWLEDGE_DIR = (
    BASE_DIR.parent
    / "data"
    / "fraud_knowledge"
)


def load_knowledge_documents():
    documents = []

    for file_path in sorted(
        KNOWLEDGE_DIR.glob("*.txt")
    ):
        content = file_path.read_text(
            encoding="utf-8"
        ).strip()

        if not content:
            continue

        documents.append(
            {
                "source": file_path.name,
                "content": content,
            }
        )

    return documents