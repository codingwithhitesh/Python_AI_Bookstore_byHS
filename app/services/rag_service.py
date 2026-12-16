from pathlib import Path
from fastapi import HTTPException

from app.core.config import settings


def _get_vector_store():
    from langchain_chroma import Chroma
    from langchain_ollama import OllamaEmbeddings

    embeddings = OllamaEmbeddings(
        model=settings.ollama_embedding_model,
        base_url=settings.ollama_base_url
    )
    return Chroma(
        collection_name="jaipur_bookstore_docs",
        embedding_function=embeddings,
        persist_directory=settings.chroma_dir
    )


def ingest_pdfs() -> int:
    # Reads PDF files in ./docs, splits into chunks, embeds and stores them.
    from langchain_community.document_loaders import PyPDFLoader
    from langchain_text_splitters import RecursiveCharacterTextSplitter

    directory = Path(settings.pdf_directory)
    pdf_files = list(directory.glob("*.pdf"))
    if not pdf_files:
        return 0

    documents = []
    for pdf_path in pdf_files:
        loader = PyPDFLoader(str(pdf_path))
        documents.extend(loader.load())

    splitter = RecursiveCharacterTextSplitter(chunk_size=900, chunk_overlap=150)
    chunks = splitter.split_documents(documents)
    store = _get_vector_store()
    store.add_documents(chunks)
    return len(chunks)


def ask_policy_question(question: str) -> str:
    from langchain_groq import ChatGroq

    if not settings.groq_api_key:
        raise HTTPException(status_code=503, detail="Add GROQ_API_KEY to .env")
    store = _get_vector_store()
    matches = store.similarity_search_with_relevance_scores(question, k=3)
    context = "\n---\n".join(doc.page_content for doc, score in matches if score >= 0.45)

    if not context:
        return "I could not find that information in the bookstore documents."

    model = ChatGroq(api_key=settings.groq_api_key, model=settings.groq_model, temperature=0)
    prompt = f"""
You are a Jaipur Book Store support assistant.
Answer ONLY using the official document context below.
If the answer is not present, say you do not know.

OFFICIAL DOCUMENT CONTEXT:
{context}

CUSTOMER QUESTION:
{question}
"""
    return str(model.invoke(prompt).content)
