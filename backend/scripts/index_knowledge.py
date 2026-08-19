import os
import sys


BACKEND_DIR = os.path.abspath(
    os.path.join(
        os.path.dirname(__file__),
        ".."
    )
)

sys.path.insert(
    0,
    BACKEND_DIR
)


from app.ai.rag import index_knowledge


if __name__ == "__main__":
    index_knowledge()