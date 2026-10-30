import uuid

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from shapemind.agent.conversation import Conversation
from shapemind.agent.loop import run
from shapemind.agent.models import AgentRun

app = FastAPI(title="ShapeMind")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],  # the Vite dev server (question box)
    allow_methods=["POST"],
    allow_headers=["Content-Type"],
)

conversations: dict[str, Conversation] = {}  # in memory


class ChatRequest(BaseModel):
    question: str
    conversation_id: str | None = None  # None: start a new conversation


class ChatResponse(BaseModel):
    conversation_id: str
    run: AgentRun


@app.post("/api/chat")
async def chat(request: ChatRequest) -> ChatResponse:
    conversation_id = request.conversation_id
    if conversation_id not in conversations:  # no id yet, or lost after a restart
        conversation_id = str(uuid.uuid4())  # random, cannot be guessed
        conversations[conversation_id] = Conversation()
    else:
        conversation_id = request.conversation_id

    conversation = conversations[conversation_id]
    agent_run = await run(question=request.question, conversation=conversation)
    return ChatResponse(conversation_id=conversation_id, run=agent_run)
