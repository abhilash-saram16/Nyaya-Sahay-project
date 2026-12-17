import os
from langchain_groq import ChatGroq
from src.vectorstore import get_vectorstore, collection_count
from src.prompts import PROMPT

def get_llm():
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise EnvironmentError("GROQ_API_KEY is missing. Add it to your .env file.")
    model = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")
    return ChatGroq(
        model=model,
        temperature=0.1,
        api_key=api_key,
    )

def answer_question(question: str, language: str = "English", k: int = 5):
    if collection_count() == 0:
        raise RuntimeError("The legal knowledge base is empty. Add legal PDFs and click Build / Rebuild knowledge base.")

    vectorstore = get_vectorstore()
    matches = vectorstore.similarity_search_with_score(question, k=k)
    if not matches:
        return {
            "answer": "I could not find relevant material in the indexed legal documents. Please add an appropriate official document or consult a qualified legal professional.",
            "sources": [],
        }

    context_parts = []
    sources = []
    seen_sources = set()
    for doc, score in matches:
        source_name = doc.metadata.get("source", "Unknown document")
        page = doc.metadata.get("page", "Unknown")
        context_parts.append(
            f"[Source: {source_name}, page: {page}]\n{doc.page_content}"
        )
        key = (source_name, page)
        if key not in seen_sources:
            sources.append({"source": source_name, "page": page})
            seen_sources.add(key)

    context = "\n\n---\n\n".join(context_parts)
    response = get_llm().invoke(
        PROMPT.format_messages(
            context=context,
            question=question,
            language=language,
        )
    )
    return {"answer": response.content, "sources": sources}
