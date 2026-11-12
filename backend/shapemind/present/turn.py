from shapemind.agent.models import AgentRun, Step
from shapemind.present.cards import cards
from shapemind.present.texts import Language, Texts
from shapemind.present.title import subtitle, title
from shapemind.present.tool_calls import tool_call
from shapemind.present.types import Turn
from shapemind.scene.builder import build_scene
from shapemind.tools.workspace import Workspace


def build_turn(
    run: AgentRun, workspace: Workspace, earlier: list[Step], language: Language
) -> Turn:
    """One AgentRun as the UI's Turn. earlier: the steps of past turns (a circle may need an old triangle)."""
    texts = Texts(language)
    return Turn(
        language=language,
        prompt=run.question,
        tool_calls=[tool_call(step, texts) for step in run.steps],
        answer=answer(run, texts),
        title=title(run.steps, texts),
        subtitle=subtitle(run.steps, texts),
        cards=cards(run.steps, texts),
        scene=build_scene(run.steps, workspace, earlier, texts=texts),
    )


def answer(run: AgentRun, texts: Texts) -> str:
    """Qwen's answer as it is; our own text when it stopped or failed; a note if it is still
    in another language after the retry."""
    if run.status == "stopped":
        return texts.get("answer.stopped")
    if run.status == "error":
        return texts.get(
            "answer.model_error"
        )  # the technical detail stays in run.answer
    if not run.language_ok:
        return f"{run.answer}\n\n_{texts.get('answer.wrong_language')}_"
    return run.answer
