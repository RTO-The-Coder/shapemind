from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from shapemind.agent.loop import run
from shapemind.agent.models import AgentRun

app = FastAPI(title="ShapeMind")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],  # the Vite dev server (question box)
    allow_methods=["POST"],
    allow_headers=["Content-Type"],
)


class ChatRequest(BaseModel):
    question: str


@app.post("/api/chat")
async def chat(request: ChatRequest) -> AgentRun:
    return await run(question=request.question)
