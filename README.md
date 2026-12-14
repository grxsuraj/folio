# Folio PDF RAG Chatbot

Ask questions about a local PDF from a browser. The FastAPI server serves the chat UI and a `POST /chat` endpoint. The Python pipeline splits the PDF into chunks, embeds them with MiniLM, retrieves three relevant chunks from Chroma, and sends them to Qwen3 4B through Ollama.

## Run locally

1. Install Python 3.11 and [Ollama](https://ollama.com/). Start Ollama and run `ollama pull qwen3:4b`.
2. Place your own text-based PDF at `documents/machine_learning_notes.pdf`. A source PDF and a vector index are not bundled. The initial indexing can download the embedding model.
3. From the repository root, run these commands in PowerShell:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn server:api --host 127.0.0.1 --port 8000
```

4. Open [localhost:8000](http://127.0.0.1:8000). API documentation is at [localhost:8000/docs](http://127.0.0.1:8000/docs).

No API key or Node.js build is required. The chat display resets on a page refresh and is not sent to the model as conversation history. If you replace the PDF, stop the server and rename the generated `chroma_db` folder before restarting so it builds a fresh index. Retrieval and model responses can be wrong; verify important answers against the PDF.
