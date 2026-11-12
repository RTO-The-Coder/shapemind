from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from shapemind.scene.types import Scene
from shapemind.present.texts import Language

Library = Literal["sympy", "numpy", "shapely", "scene", "llm"]


class ToolCall(BaseModel):
    """One tool card in the chat panel."""

    n: int
    library: Library
    display: str  # what was called, in plain words
    result: str  # the tool's summary, or its error


class ResultCard(BaseModel):
    """One card under the drawing."""

    label: str  # e.g. "Side c"
    value: str  # decimal only, e.g. "6.24" or "43.9° · 76.1° · 60°"


class Turn(BaseModel):
    """What the UI shows for one question: the old UI's Turn."""

    model_config = ConfigDict(validate_by_name=True, serialize_by_alias=True)

    language: Literal["en"] = "en"  # DE, FR in slice 6
    prompt: str
    tool_calls: list[ToolCall] = Field(alias="toolCalls")
    answer: str
    title: str
    subtitle: str
    cards: list[ResultCard]
    scene: Scene
    language: Language
