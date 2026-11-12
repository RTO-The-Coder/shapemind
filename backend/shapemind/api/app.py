import uuid

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from shapemind.agent.conversation import Conversation
from shapemind.agent.loop import run
from shapemind.agent.models import AgentRun
from shapemind.present.texts import Language
from shapemind.present.turn import build_turn
from shapemind.present.types import Turn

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
    language: Language = "en"


class ChatResponse(BaseModel):
    conversation_id: str
    run: AgentRun
    turn: Turn


@app.post("/api/chat")
async def chat(request: ChatRequest) -> ChatResponse:
    conversation_id = request.conversation_id
    if conversation_id not in conversations:  # no id yet, or lost after a restart
        conversation_id = str(uuid.uuid4())  # random, cannot be guessed
        conversations[conversation_id] = Conversation(language=request.language)
    else:
        conversation_id = request.conversation_id

    conversation = conversations[conversation_id]
    earlier = [step for past in conversation.runs for step in past.steps]
    agent_run = await run(question=request.question, conversation=conversation)
    turn = build_turn(
        agent_run,
        conversation.workspace,
        earlier=earlier,
        language=conversation.language,
    )
    conversation.runs.append(agent_run)
    conversation.turns.append(turn)
    return ChatResponse(conversation_id=conversation_id, run=agent_run, turn=turn)
