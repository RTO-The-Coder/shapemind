from dataclasses import dataclass, field

from pydantic_ai.messages import ModelMessage

from shapemind.agent.models import AgentRun
from shapemind.present.types import Turn
from shapemind.present.texts import Language
from shapemind.tools.workspace import Workspace


@dataclass
class Conversation:
    """What we keep between questions: the chat so far and the objects (T1, K1 …)."""

    workspace: Workspace = field(default_factory=Workspace)
    messages: list[ModelMessage] = field(default_factory=list)
    runs: list[AgentRun] = field(default_factory=list)
    turns: list[Turn] = field(default_factory=list)
    language: Language = "en"
    groups: set[str] = field(default_factory=set)  # tool groups used so far