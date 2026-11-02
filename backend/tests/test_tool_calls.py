import json

from shapemind.agent.loop import agent
from shapemind.agent.models import REJECTED, Step
from shapemind.present.tool_calls import DISPLAY, tool_call
from shapemind.tools import geometry
from shapemind.tools.result import ToolResult
from shapemind.tools.workspace import Workspace


def step_for(tool: str, arguments: dict, result: ToolResult) -> Step:
    return Step(n=1, tool=tool, arguments=json.dumps(arguments), result=result)


def test_every_agent_tool_has_a_display_text():
    tools = {
        name for toolset in agent.toolsets for name in getattr(toolset, "tools", {})
    }
    assert tools == set(DISPLAY)


def test_sas_card_shows_plain_words_real_arguments_and_summary():
    arguments = {"a": 5.0, "angle_c_deg": 60.0, "b": 7.0}
    result = geometry.triangle_from_sas(Workspace(), **arguments)
    card = tool_call(step_for("triangle_from_sas", arguments, result))
    assert card.library == "sympy"
    assert card.display == "Triangle from 2 sides + angle: a=5, C=60°, b=7"
    assert card.result == "Triangle T1 created · c ≈ 6.24"


def test_failed_tool_shows_its_error():
    result = geometry.circumcircle(Workspace(), triangle_id="T9")
    card = tool_call(step_for("circumcircle", {"triangle_id": "T9"}, result))
    assert card.display == "Circumcircle of T9"
    assert card.result.startswith("No triangle with id 'T9'")


def test_rejected_call_is_shown_as_the_models_mistake():
    result = ToolResult(
        ok=False, summary=REJECTED, error="Unknown tool name: 'area_of'"
    )
    card = tool_call(step_for("area_of", {}, result))
    assert card.library == "llm"
    assert card.display == "Rejected call: area_of"
    assert card.result == "Unknown tool name: 'area_of'"
