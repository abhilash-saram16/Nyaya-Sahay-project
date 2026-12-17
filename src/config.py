import os
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "data"
LEGAL_DOCS_DIR = DATA_DIR / "legal_docs"
UPLOAD_DIR = DATA_DIR / "user_uploads"
CHROMA_DIR = PROJECT_ROOT / "chroma_db"
COLLECTION_NAME = os.getenv("CHROMA_COLLECTION", "nyay_sahay_legal_docs")

def ensure_directories():
    for folder in (DATA_DIR, LEGAL_DOCS_DIR, UPLOAD_DIR, CHROMA_DIR):
        folder.mkdir(parents=True, exist_ok=True)
