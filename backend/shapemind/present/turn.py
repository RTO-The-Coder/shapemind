from shapemind.agent.models import AgentRun, Step
from shapemind.present.cards import cards
from shapemind.present.title import subtitle, title
from shapemind.present.tool_calls import tool_call
from shapemind.present.types import Turn
from shapemind.scene.builder import build_scene
from shapemind.tools.workspace import Workspace


def build_turn(run: AgentRun, workspace: Workspace, earlier: list[Step]) -> Turn:
    """One AgentRun as the UI's Turn. earlier: the steps of past turns (a circle may need an old triangle)."""
    return Turn(
        prompt=run.question,
        tool_calls=[tool_call(step) for step in run.steps],
        answer=run.answer,
        title=title(run.steps),
        subtitle=subtitle(run.steps),
        cards=cards(run.steps),
        scene=build_scene(run.steps, workspace, earlier),
    )
