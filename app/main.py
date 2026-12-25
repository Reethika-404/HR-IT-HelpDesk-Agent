
import os
from pathlib import Path
import traceback
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from contextlib import asynccontextmanager
from app.rag.vector_store import index_documents

from app.agent.graph import workmate_graph


# Load environment variables
load_dotenv()

PROJECT_ROOT = Path(__file__).resolve().parents[1]
FRONTEND_DIR = PROJECT_ROOT / "frontend"

# Demo identity is configured on the server, not supplied by the browser.
# Leave unset to deny employee-specific queries.
DEMO_EMPLOYEE_ID = (
    os.getenv("DEMO_AUTHENTICATED_EMPLOYEE_ID") or None
)
print("DEBUG - Demo employee ID:", repr(DEMO_EMPLOYEE_ID))
@asynccontextmanager
async def lifespan(app: FastAPI):
    print("Initializing WorkMate AI...")
    index_documents()
    print("WorkMate AI is ready!")

    yield
app = FastAPI(
    title="WorkMate AI",
    description="HR and IT Helpdesk Assistant",
    lifespan=lifespan
)


class ChatRequest(BaseModel):
    question: str


@app.get("/")
async def home():
    return FileResponse(FRONTEND_DIR / "index.html")


@app.post("/api/chat")
async def chat(request: ChatRequest):
    question = request.question.strip()

    if not question:
        raise HTTPException(
            status_code=400,
            detail="Please enter a question."
        )

    initial_state = {
        "user_question": question,
        "authenticated_employee_id": DEMO_EMPLOYEE_ID
    }

    try:
        print("DEBUG - Initial graph state:", initial_state)
        result = await workmate_graph.ainvoke(initial_state)

        return {
            "answer": result.get(
                "response",
                "Sorry, I couldn't generate a response."
            ),
            "sources": result.get("sources") or []
        }

    except Exception as error:
        print("WorkMate AI error:", error)
        print(traceback.format_exc())

        raise HTTPException(
            status_code=500,
            detail="Something went wrong. Please try again."
        )


# Serve CSS and JavaScript files
app.mount(
    "/static",
    StaticFiles(directory=str(FRONTEND_DIR)),
    name="static"
)

