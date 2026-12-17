from langchain_huggingface import HuggingFaceEmbeddings

# Multilingual sentence-transformer: supports English, Telugu and Hindi semantic search.
MODEL_NAME = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"

def get_embeddings():
    return HuggingFaceEmbeddings(
        model_name=MODEL_NAME,
        model_kwargs={"device": "cpu"},
        encode_kwargs={"normalize_embeddings": True},
    )
