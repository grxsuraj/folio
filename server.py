from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
from starlette.concurrency import run_in_threadpool

api = FastAPI(title="Folio PDF Chat")
FRONTEND = Path(__file__).resolve().parent / "frontend" / "index.html"


class Question(BaseModel):
    question: str = Field(min_length=1, max_length=2000)


@api.get("/", include_in_schema=False)
def home():
    return FileResponse(FRONTEND)


def answer_question(question: str) -> str:
    from app import get_answer

    return get_answer(question)


@api.post("/chat")
async def chat(payload: Question):
    question = payload.question.strip()
    if not question:
        raise HTTPException(422, "Enter a question first.")
    try:
        answer = await run_in_threadpool(answer_question, question)
    except FileNotFoundError:
        raise HTTPException(503, "Add your notes PDF to the documents folder and try again.") from None
    except (ConnectionError, OSError):
        raise HTTPException(503, "Check that Ollama is running and the model is installed.") from None
    except Exception as exc:
        from ollama import ResponseError

        if isinstance(exc, ResponseError):
            raise HTTPException(503, "Ollama could not answer. Check that qwen3:4b is installed.") from None
        raise
    if not answer:
        raise HTTPException(502, "The model returned an empty answer. Try again.")
    return {"answer": answer}
