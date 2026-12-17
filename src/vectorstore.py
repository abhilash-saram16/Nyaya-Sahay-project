from langchain_chroma import Chroma
from src.config import CHROMA_DIR, COLLECTION_NAME
from src.embeddings import get_embeddings

def get_vectorstore():
    return Chroma(
        collection_name=COLLECTION_NAME,
        persist_directory=str(CHROMA_DIR),
        embedding_function=get_embeddings(),
    )

def collection_count():
    try:
        return get_vectorstore()._collection.count()
    except Exception:
        return 0
