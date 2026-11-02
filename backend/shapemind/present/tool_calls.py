import json

from shapemind.agent.models import REJECTED, Step
from shapemind.present.types import ToolCall
from shapemind.tools import geometry


TOOL_MODULES = [geometry]  # each module declares its LIBRARY once

DISPLAY = {
    "triangle_from_sas": "Triangle from 2 sides + angle: a={a:g}, C={angle_c_deg:g}°, b={b:g}",
    "triangle_from_sss": "Triangle from 3 sides: a={a:g}, b={b:g}, c={c:g}",
    "triangle_from_ssa": "Triangle from 2 sides + opposite angle: a={a:g}, b={b:g}, A={angle_a_deg:g}°",
    "circumcircle": "Circumcircle of {triangle_id}",
}


def library_of(tool: str) -> str:
    """The LIBRARY of the tools module that has this tool."""
    for module in TOOL_MODULES:
        if hasattr(module, tool):
            return module.LIBRARY
    return "llm"


def tool_call(step: Step) -> ToolCall:
    """One Step as the tool card the UI shows."""
    result = step.result
    if result.summary == REJECTED:  # Qwen's mistake: unknown tool or bad arguments
        return ToolCall(
            n=step.n,
            library="llm",
            display=f"Rejected call: {step.tool}",
            result=result.error or "",
        )

    display = DISPLAY[step.tool].format(**json.loads(s=step.arguments))
    text = result.summary if result.ok else result.error or ""
    return ToolCall(
        n=step.n, library=library_of(step.tool), display=display, result=text
    )
