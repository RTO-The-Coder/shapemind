from typing import Literal

from pydantic import BaseModel

from shapemind.tools.result import ToolResult

REJECTED = "Tool call rejected"  # summary of a call Pydantic AI refused


class Step(BaseModel):
    """One tool call the agent made."""

    n: int  # 1, 2, 3 … in call order
    tool: str  # e.g. "triangle_from_sas"
    arguments: str  # JSON text exactly as the LLM sent it
    result: ToolResult


class AgentRun(BaseModel):
    """Everything that happened for one question. This is what the UI will get."""

    question: str
    model: str
    steps: list[Step] = []
    answer: str = ""
    status: Literal["answered", "stopped", "error"] = "stopped"
    duration_ms: int = 0
    max_tokens_in: int = 0  # biggest single LLM call: what must fit in Qwen's context
    tokens_in: int = 0  # all LLM calls of this question together
    language_ok: bool = (
        True  # False: still another language after the one retry; the UI shows a note
    )
