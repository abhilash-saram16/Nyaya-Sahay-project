import streamlit as st
from pathlib import Path
from dotenv import load_dotenv

from src.config import DATA_DIR, UPLOAD_DIR, ensure_directories
from src.ingest import ingest_documents, list_pdf_files
from src.rag import answer_question

load_dotenv()
ensure_directories()

st.set_page_config(page_title="Nyay Sahay | Legal Assistant", page_icon="⚖️", layout="wide")

st.markdown("""
<style>
.block-container {max-width: 1100px; padding-top: 2rem;}
.small-note {font-size: .85rem; color: #777;}
</style>
""", unsafe_allow_html=True)

with st.sidebar:
    st.title("⚖️ Nyay Sahay")
    st.caption("AI-powered Indian legal information assistant")
    language = st.selectbox("Answer language", ["English", "తెలుగు (Telugu)", "हिन्दी (Hindi)"])
    st.divider()
    st.subheader("Knowledge base")
    pdfs = list_pdf_files()
    st.write(f"PDF documents available: **{len(pdfs)}**")
    uploaded = st.file_uploader("Add legal PDF documents", type=["pdf"], accept_multiple_files=True)
    if uploaded:
        for item in uploaded:
            safe_name = Path(item.name).name
            destination = UPLOAD_DIR / safe_name
            destination.write_bytes(item.getvalue())
        st.success("Uploaded PDF(s). Click the button below to index them.")
    if st.button("Build / Rebuild knowledge base", use_container_width=True):
        if not list_pdf_files():
            st.warning("Add at least one legal PDF to data/legal_docs or upload one here.")
        else:
            with st.spinner("Reading PDFs, splitting text and creating embeddings..."):
                try:
                    count = ingest_documents()
                    st.success(f"Indexed {count} text chunks.")
                except Exception as exc:
                    st.error(f"Indexing failed: {exc}")
                    st.exception(exc)
    st.divider()
    if st.button("Clear chat", use_container_width=True):
        st.session_state.messages = []
        st.rerun()
    st.caption("Tip: use official, current legal texts and rebuild the index whenever documents change.")

st.title("Nyay Sahay")
st.write("Ask questions about Indian laws and legal documents in English, Telugu or Hindi.")
st.info(
    "Nyay Sahay provides general legal information for learning and awareness. "
    "It is not a lawyer, does not create an advocate-client relationship, and is not a substitute "
    "for advice from a qualified legal professional."
)

if "messages" not in st.session_state:
    st.session_state.messages = []

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        if message.get("sources"):
            with st.expander("Sources used"):
                for source in message["sources"]:
                    st.markdown(f"- **{source['source']}** — page {source['page']}")

question = st.chat_input("Ask a legal question…")
if question:
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):
        with st.spinner("Searching legal documents and preparing an answer..."):
            try:
                result = answer_question(question, language)
                st.markdown(result["answer"])
                if result["sources"]:
                    with st.expander("Sources used", expanded=True):
                        for source in result["sources"]:
                            st.markdown(f"- **{source['source']}** — page {source['page']}")
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": result["answer"],
                    "sources": result["sources"],
                })
            except Exception as exc:
                error_text = f"Something went wrong: {exc}"
                st.error(error_text)
                st.caption("Check your GROQ_API_KEY, installed packages and whether the knowledge base has been indexed.")
                st.session_state.messages.append({"role": "assistant", "content": error_text})

with st.expander("Example questions"):
    st.markdown("""
    - Explain the fundamental rights under the Constitution of India.
    - What does the uploaded document say about consumer rights?
    - Explain this legal provision in simple Telugu.
    - What is the difference between BNS and IPC?
    """)
