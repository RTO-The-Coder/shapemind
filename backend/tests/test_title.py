from shapemind.agent.models import Step
from shapemind.present.title import subtitle, title
from shapemind.tools.result import ToolResult

OK = ToolResult(ok=True, summary="ok")
FAILED = ToolResult(ok=False, summary="No such triangle", error="…")


def step(n: int, tool: str, result: ToolResult) -> Step:
    return Step(n=n, tool=tool, arguments="{}", result=result)


def test_question_1_title():
    steps = [step(1, "triangle_from_sas", OK), step(2, "circumcircle", OK)]
    assert title(steps) == "Solve a triangle + circumcircle"
    assert subtitle(steps) == "multi-step tool chaining"


def test_each_part_appears_once():
    assert (
        title([step(1, "triangle_from_sas", OK), step(2, "triangle_from_sss", OK)])
        == "Solve a triangle"
    )


def test_nothing_succeeded():
    assert title([step(1, "triangle_from_sss", FAILED)]) == "No result"
    assert subtitle([step(1, "triangle_from_sss", FAILED)]) == "single tool call"
    assert (title([]), subtitle([])) == ("No result", "no tool call")
