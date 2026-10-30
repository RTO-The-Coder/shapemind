from dataclasses import dataclass, field

from pydantic_ai.messages import ModelMessage

from shapemind.tools.workspace import Workspace


@dataclass
class Conversation:
    """What we keep between questions: the chat so far and the objects (T1, K1 …)."""

    workspace: Workspace = field(default_factory=Workspace)
    messages: list[ModelMessage] = field(default_factory=list)
