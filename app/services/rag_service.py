from pathlib import Path
from fastapi import HTTPException

from langchain_chroma import Chroma
from langchain_ollama import OllamaEmbeddings
from langchain_groq import ChatGroq

from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter

from app.core.config import settings


# 1. CREATE VECTOR DATABASE

def _get_vector_store():

    embeddings = OllamaEmbeddings(
        model=settings.ollama_embedding_model,
        base_url=settings.ollama_base_url
    )

    store = Chroma(
        collection_name="jaipur_bookstore_docs",
        embedding_function=embeddings,
        persist_directory=settings.chroma_dir
    )

    return store


# 2. READ PDF AND STORE EMBEDDINGS

def ingest_pdfs() -> int:

    pdf_files = list(Path(settings.pdf_directory).glob("*.pdf"))

    if not pdf_files:
        return 0

    documents = []

    # Load PDF documents
    for pdf in pdf_files:
        loader = PyPDFLoader(str(pdf))
        documents.extend(loader.load())

    # Split documents into chunks
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=900,
        chunk_overlap=150
    )

    chunks = splitter.split_documents(documents)

    # Store chunks in Chroma
    store = _get_vector_store()
    store.add_documents(chunks)

    return len(chunks)


# 3. ANSWER QUESTIONS USING PDF DOCUMENTS

def ask_policy_question(question: str) -> str:

    if not settings.groq_api_key:
        raise HTTPException(
            status_code=503,
            detail="Add GROQ_API_KEY to .env"
        )

    # Get vector database
    store = _get_vector_store()

    # Search for relevant documents
    results = store.similarity_search_with_relevance_scores(
        question,
        k=3
    )

    # Collect relevant text
    context = ""

    for doc, score in results:
        if score >= 0.45:
            context += doc.page_content + "\n---\n"

    if not context:
        return "I could not find that information in the bookstore documents."

    # Create AI model
    model = ChatGroq(
        api_key=settings.groq_api_key,
        model=settings.groq_model,
        temperature=0
    )

    # Create prompt
    prompt = f"""
You are a Jaipur Book Store support assistant.

Answer only using the document information below.
If the answer is not present, say you do not know.

DOCUMENT INFORMATION:
{context}

CUSTOMER QUESTION:
{question}
"""

    # Get AI response
    response = model.invoke(prompt)

    return str(response.content)