<div align="center">

![Folio: Ask your notes. Local PDF chat with RAG, FastAPI, and Ollama.](assets/folio-banner.svg)

**Ask a question about your PDF. Folio finds the relevant passages and uses them to answer.**

[Quick start](#quick-start) · [Architecture](#how-it-works) · [API](#api) · [Project layout](#project-layout)

</div>

## Ask your notes

When a concept is buried in a long PDF, searching for an exact word only gets you so far. Folio searches for passages by meaning and gives a local language model those passages as context. It's a small, single-document app designed to make the full RAG (Retrieval-Augmented Generation) pipeline easy to follow.

| Try asking | What to check |
| :--- | :--- |
| “What is overfitting in simple words?” | Does the explanation match the definition in your PDF? |
| “How does cross-validation help evaluate a model?” | Does the answer capture the steps your notes describe? |
| A question outside your PDF's topic | Does the model admit when the notes don't cover it? |

## How it works

```mermaid
flowchart LR
    A["Text-based PDF"] --> B["Split into overlapping chunks"]
    B --> C["Embed chunks with MiniLM"]
    C --> D[("Chroma index")]
    E["Browser question"] --> F["FastAPI: POST /chat"]
    F --> D
    D -->|Up to 3 relevant chunks| G["Ollama: Qwen3 4B"]
    F -->|Original question| G
    G --> H["Answer in the chat"]
```

| Part | Implementation |
| :--- | :--- |
| Document indexing | LangChain loads the PDF and splits it into 500-character chunks with 50-character overlap. |
| Retrieval | Hugging Face MiniLM embeddings and a persistent Chroma index retrieve up to three passages. |
| Generation | Ollama runs Qwen3 4B locally. The prompt asks the model to use only the retrieved context. |
| Web app | FastAPI serves the HTML/CSS/JavaScript chat and its JSON API on the same port. No Node.js build. |

## Quick start

Install **Python 3.11** and **Ollama**. Start Ollama, then run the following in **Windows PowerShell**:

```powershell
git clone https://github.com/grxsuraj/folio.git
cd folio
ollama pull qwen3:4b
New-Item -ItemType Directory -Force documents | Out-Null
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Put your own **text-based PDF** at `documents/machine_learning_notes.pdf`. No source PDF or vector index is bundled.

```powershell
.\.venv\Scripts\python.exe -m uvicorn server:api --host 127.0.0.1 --port 8000
```

Open **[the chat](http://127.0.0.1:8000)** or **[interactive API docs](http://127.0.0.1:8000/docs)**. The first question may take longer while Folio downloads the embedding model and builds the index. No API key is required.

## API

`POST /chat` takes a question and returns a JSON object with an `answer` field. Try it directly in PowerShell:

```powershell
$body = @{ question = "What is overfitting?" } | ConvertTo-Json
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/chat -ContentType "application/json" -Body $body
```

## Project layout

```text
folio/
├── app.py                PDF indexing, retrieval, and generation
├── server.py             FastAPI routes for the page and chat API
├── frontend/index.html   Chat interface
├── test_ollama.py         Standalone Ollama smoke check
└── requirements.txt      Python dependencies
```

## What to know

- **Changing the PDF:** Stop the server, replace the PDF and rename the generated `chroma_db` folder before restarting. Folio will build a fresh index.
- **Current scope:** One indexed text PDF, no OCR or source citations. Chat history stays on the page until you clear it or reload. Previous messages aren't passed to the model.
- **Answer quality:** Relevant passages help ground answers, but don't guarantee accuracy. Check important details against the PDF.

**Possible next steps:** Show source page numbers, add PDF upload, and test retrieval with a small set of known-answer questions.
