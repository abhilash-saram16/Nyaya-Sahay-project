from pathlib import Path
import hashlib

from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_chroma import Chroma
from src.config import LEGAL_DOCS_DIR, UPLOAD_DIR, CHROMA_DIR, COLLECTION_NAME, ensure_directories
from src.embeddings import get_embeddings

def list_pdf_files():
    ensure_directories()
    return sorted(list(LEGAL_DOCS_DIR.glob("*.pdf")) + list(UPLOAD_DIR.glob("*.pdf")))

def load_pdfs():
    documents = []
    for pdf_path in list_pdf_files():
        try:
            loader = PyPDFLoader(str(pdf_path))
            pages = loader.load()
            for page in pages:
                page.metadata["source"] = pdf_path.name
                page.metadata["page"] = int(page.metadata.get("page", 0)) + 1
                page.metadata["file_path"] = str(pdf_path)
            documents.extend(pages)
        except Exception as exc:
            raise RuntimeError(f"Could not read {pdf_path.name}: {exc}") from exc
    return documents

def ingest_documents():
    ensure_directories()
    docs = load_pdfs()
    if not docs:
        raise ValueError("No readable PDF pages found. Add PDFs to data/legal_docs or upload them in the app.")

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=150,
        separators=["\n\n", "\n", "।", ".", " ", ""],
    )
    chunks = splitter.split_documents(docs)
    chunks = [chunk for chunk in chunks if chunk.page_content.strip()]
    if not chunks:
        raise ValueError("The PDFs did not contain extractable text. Scanned PDFs may need OCR first.")

    # Deterministic IDs make the collection easier to inspect and avoid accidental duplicate IDs.
    ids = []
    for index, chunk in enumerate(chunks):
        raw = f"{chunk.metadata.get('source')}|{chunk.metadata.get('page')}|{index}|{chunk.page_content}"
        ids.append(hashlib.sha256(raw.encode("utf-8")).hexdigest())

    try:
        existing = Chroma(
            collection_name=COLLECTION_NAME,
            persist_directory=str(CHROMA_DIR),
            embedding_function=get_embeddings(),
        )
        existing.delete_collection()
    except Exception:
        pass

    Chroma.from_documents(
        documents=chunks,
        embedding=get_embeddings(),
        ids=ids,
        collection_name=COLLECTION_NAME,
        persist_directory=str(CHROMA_DIR),
    )
    return len(chunks)
