# Nyay Sahay – AI-Powered Indian Legal Information Assistant

A multilingual Retrieval-Augmented Generation (RAG) application built with Python, LangChain, Groq, HuggingFace sentence-transformers, ChromaDB and Streamlit.

## Features

- Ask questions in English, Telugu or Hindi.
- Retrieve answers from PDFs that you provide.
- Display source document names and page numbers.
- Upload additional legal PDFs through the Streamlit sidebar.
- Build/rebuild a persistent ChromaDB knowledge base.
- Uses local multilingual embeddings; Groq is used for answer generation.

## Architecture

**Ingestion:** PDF files → PyPDFLoader → RecursiveCharacterTextSplitter → multilingual HuggingFace embeddings → ChromaDB.

**Question answering:** user question → multilingual semantic retrieval → retrieved context → Groq chat model → answer and source list.

## 1. Requirements

- Python 3.10 or 3.11 recommended.
- Internet connection for installing packages, downloading the embedding model the first time, and calling Groq.
- Groq API key.
- Official legal PDFs that you have checked for currency and authenticity.

## 2. Setup (Windows PowerShell)

```powershell
cd path\to\Nyay-Sahay
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

If PowerShell blocks activation, use Command Prompt:

```cmd
.venv\Scripts\activate.bat
```

## 3. Configure Groq

1. Create an API key in the Groq developer console.
2. Copy `.env.example` to a new file named `.env`.
3. Put your key in `GROQ_API_KEY`.
4. Do not upload `.env` to GitHub.

The default model is configured through `GROQ_MODEL`. If Groq changes model availability for your account, set this variable to a currently supported chat model in your Groq console.

## 4. Add legal PDFs

Put official, text-based PDFs in:

```text
data/legal_docs/
```

You can also upload PDFs from the app sidebar. Start with a small, verified set such as the Constitution of India, BNS 2023, BNSS 2023, BSA 2023 and Consumer Protection Act 2019.

Prefer official India Code and government sources. Record the document version, amendment status and effective date. Do not assume an old PDF is current law.

Scanned/image-only PDFs may not contain extractable text. OCR them before ingestion.

## 5. Build the vector database

Run the app:

```powershell
streamlit run app.py
```

In the sidebar, click **Build / Rebuild knowledge base**. The first run downloads the multilingual embedding model and may take a few minutes. The Chroma database is stored locally in `chroma_db/`.

Every rebuild recreates the collection from PDFs in `data/legal_docs/` and `data/user_uploads/`.

## 6. Test

Try questions such as:

- Explain the fundamental rights described in the Constitution PDF.
- Summarize the section in the uploaded document about [topic].
- Explain this provision in simple Telugu.
- Explain this provision in simple Hindi.

The answer is grounded in retrieved chunks, not guaranteed to be a complete statement of the law. Check the cited PDF and current official legislation before relying on it.

## 7. Project structure

```text
Nyay-Sahay/
├── app.py
├── requirements.txt
├── .env.example
├── .gitignore
├── README.md
├── data/
│   ├── legal_docs/
│   └── user_uploads/
├── chroma_db/
└── src/
    ├── __init__.py
    ├── config.py
    ├── embeddings.py
    ├── ingest.py
    ├── prompts.py
    ├── rag.py
    └── vectorstore.py
```

## 8. Important limitations and safety

- This is a legal-information and learning tool, not a lawyer or legal-advice service.
- Retrieval quality depends on the quality, coverage and currency of your PDFs.
- Page references refer to PDF page numbering as extracted by the loader, not necessarily printed page labels.
- The multilingual embedding model supports semantic retrieval across languages, but Telugu/Hindi answer quality depends on the LLM and should be evaluated.
- Scanned PDFs require OCR; tables and complex layouts may extract poorly.
- Do not upload confidential client documents or personal data unless you have a lawful basis and appropriate safeguards.
- Before deployment, add authentication, file-size limits, upload validation, rate limiting, privacy disclosures and stronger evaluation.
- Verify all laws against current official sources and amendments.

## 9. Suggested improvements

1. Add BM25 + vector hybrid retrieval.
2. Add a cross-encoder reranker.
3. Add OCR for scanned PDFs.
4. Add legal-domain evaluation questions and faithfulness checks.
5. Add a legal-aid directory with verified contact information.
6. Add a document date/version filter.
7. Add tests for retrieval and source attribution.
