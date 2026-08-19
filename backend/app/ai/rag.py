import os
from pathlib import Path

import psycopg2
from dotenv import load_dotenv
from sentence_transformers import SentenceTransformer

from app.ai.knowledge_loader import load_knowledge_documents


# ---------------------------------------------------------
# Load environment variables from backend/.env
# ---------------------------------------------------------

BACKEND_DIR = Path(__file__).resolve().parents[2]

ENV_PATH = BACKEND_DIR / ".env"

load_dotenv(ENV_PATH)


# ---------------------------------------------------------
# Embedding model
# ---------------------------------------------------------

EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"

embedding_model = SentenceTransformer(
    EMBEDDING_MODEL
)


# ---------------------------------------------------------
# Database configuration
# ---------------------------------------------------------

DATABASE_URL = os.getenv("DATABASE_URL")


def get_connection():
    if not DATABASE_URL:
        raise ValueError(
            "DATABASE_URL is not configured. "
            "Check backend/.env"
        )

    return psycopg2.connect(DATABASE_URL)


# ---------------------------------------------------------
# Build knowledge chunks
# ---------------------------------------------------------

def build_chunks():

    documents = load_knowledge_documents()

    chunks = []

    for document in documents:

        content = document["content"]

        chunks.append(
            {
                "source": document["source"],
                "content": content,
            }
        )

    return chunks


# ---------------------------------------------------------
# Index knowledge into PostgreSQL + pgvector
# ---------------------------------------------------------

def index_knowledge():

    chunks = build_chunks()

    connection = get_connection()

    try:

        cursor = connection.cursor()

        cursor.execute(
            "DELETE FROM knowledge_chunks"
        )

        for chunk in chunks:

            vector = embedding_model.encode(
                chunk["content"]
            )

            vector_string = (
                "["
                + ",".join(
                    str(float(value))
                    for value in vector
                )
                + "]"
            )

            cursor.execute(
                """
                INSERT INTO knowledge_chunks
                (source, content, embedding, metadata)
                VALUES (%s, %s, %s::vector, %s)
                """,
                (
                    chunk["source"],
                    chunk["content"],
                    vector_string,
                    "{}"
                )
            )

        connection.commit()

        print(
            f"Indexed {len(chunks)} knowledge chunks."
        )

    finally:
        connection.close()


# ---------------------------------------------------------
# Semantic similarity search
# ---------------------------------------------------------

def search_knowledge(
    query: str,
    top_k: int = 3
):

    query_vector = embedding_model.encode(
        query
    )

    vector_string = (
        "["
        + ",".join(
            str(float(value))
            for value in query_vector
        )
        + "]"
    )

    connection = get_connection()

    try:

        cursor = connection.cursor()

        cursor.execute(
            """
            SELECT
                source,
                content,
                1 - (
                    embedding <=> %s::vector
                ) AS similarity
            FROM knowledge_chunks
            ORDER BY embedding <=> %s::vector
            LIMIT %s
            """,
            (
                vector_string,
                vector_string,
                top_k
            )
        )

        rows = cursor.fetchall()

        return [
            {
                "source": row[0],
                "content": row[1],
                "similarity": float(row[2])
            }
            for row in rows
        ]

    finally:
        connection.close()