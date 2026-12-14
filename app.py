
from pathlib import Path

import ollama

from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma


# ----------------------------------------
# 1. Project configuration
# ----------------------------------------

BASE_DIR = Path(__file__).resolve().parent
PDF_PATH = BASE_DIR / "documents" / "machine_learning_notes.pdf"
CHROMA_PATH = BASE_DIR / "chroma_db"
MODEL_NAME = "qwen3:4b"


# ----------------------------------------
# 2. Create the embedding model
# ----------------------------------------

print("Loading embedding model...")

embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)


# ----------------------------------------
# 3. Load or create the vector database
# ----------------------------------------

if (CHROMA_PATH / "chroma.sqlite3").is_file():
    print("Existing Chroma database found. Loading...")

    vectorstore = Chroma(
        persist_directory=str(CHROMA_PATH),
        embedding_function=embeddings
    )

else:
    print("Creating a new Chroma database...")

    if not PDF_PATH.is_file():
        raise FileNotFoundError(
            f"PDF not found: {PDF_PATH}"
        )

    # Load PDF
    loader = PyPDFLoader(PDF_PATH)
    documents = loader.load()

    print("Number of PDF pages:", len(documents))

    # Split PDF text into chunks
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=50
    )

    chunks = text_splitter.split_documents(documents)

    print("Number of chunks:", len(chunks))

    # Save chunks and their embeddings in Chroma
    vectorstore = Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        persist_directory=str(CHROMA_PATH)
    )

    print("PDF indexed successfully!")


# ----------------------------------------
# 4. Create the retriever
# ----------------------------------------

retriever = vectorstore.as_retriever(
    search_kwargs={"k": 3}
)


# ----------------------------------------
# 5. Create the RAG answer function
# ----------------------------------------

def get_answer(question: str) -> str:
    """
    Retrieve relevant PDF chunks and generate
    an answer using the local Ollama model.
    """

    # Search for relevant PDF chunks
    results = retriever.invoke(question)

    if not results:
        return "I could not find relevant information in your PDF."

    # Combine retrieved chunks into context
    context = "\n\n".join(
        result.page_content for result in results
    )

    # Give the question and PDF context to the LLM
    prompt = f"""
You are a helpful assistant for Machine Learning notes.

Answer the question using only the provided context.
If the context does not contain the answer, say:
"I could not find that information in your notes."

Explain concepts clearly in simple language.
Do not invent facts.

Context:
{context}

Question:
{question}

Answer:
"""

    # Generate an answer with Ollama
    response = ollama.chat(
        model=MODEL_NAME,
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    return response["message"]["content"].strip()


# ----------------------------------------
# 6. Allow a quick terminal test
# ----------------------------------------

if __name__ == "__main__":
    question = input("Ask a question about your PDF: ")
    answer = get_answer(question)

    print("\nAnswer:")
    print(answer)
