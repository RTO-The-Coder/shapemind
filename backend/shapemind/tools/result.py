from pydantic import BaseModel, Field


class ToolResult(BaseModel):
    """What every tool returns. The agent reads it; later the UI will too."""

    ok: bool
    summary: str  # one short line for the LLM
    values: dict[str, float] = {}  # all numbers, full precision
    exact: dict[str, str] = {}  # exact forms, only when ≤ 12 characters
    ids: list[str] = []  # objects created, e.g. ["T1"]
    warnings: list[str] = []  # e.g. "two solutions exist"
    error: str | None = None  # the message when ok is False
    error_key: str | None = Field(
        default=None, exclude=True
    )  # for our cards only: hidden from Qwen
    error_args: dict[str, float | str] = Field(
        default={}, exclude=True
    )  # (and from the API JSON)
