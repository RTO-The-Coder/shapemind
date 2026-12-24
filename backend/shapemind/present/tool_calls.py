import json

from shapemind.agent.models import REJECTED, Step
from shapemind.present.cards import ENGLISH, number
from shapemind.present.texts import Texts
from shapemind.present.types import ToolCall
from shapemind.tools import circles, coordinates, geometry, shapes, solids


TOOL_MODULES = [geometry, circles, shapes, coordinates, solids]  # each module declares its LIBRARY once


def library_of(tool: str) -> str:
    """The LIBRARY of the tools module that has this tool."""
    for module in TOOL_MODULES:
        if hasattr(module, tool):
            return module.LIBRARY
    return "llm"


def plain(value, texts: Texts):
    """A number as given (2.5, not 2.50) in the language's style; text like "T1" stays as it is."""
    if isinstance(value, (int, float)):
        return f"{value:g}".replace(".", texts.get("number.decimal"))
    return value


def tool_call(step: Step, texts: Texts = ENGLISH) -> ToolCall:
    """One Step as the tool card the UI shows, in the turn's language."""
    result = step.result
    if result.summary == REJECTED:  # Qwen's mistake: unknown tool or bad arguments
        return ToolCall(
            n=step.n,
            library="llm",
            display=texts.get("tool.rejected", tool=step.tool),
            result=texts.get(
                "result.rejected"
            ),  # Pydantic AI's message stays in AgentRun.steps
        )

    args = {
        name: plain(value, texts) for name, value in json.loads(step.arguments).items()
    }
    display = texts.get(f"tool.{step.tool}", **args)
    return ToolCall(
        n=step.n,
        library=library_of(step.tool),
        display=display,
        result=result_line(step, args, texts),
    )


def result_line(step: Step, args: dict, texts: Texts) -> str:
    """The card's result line, built from the tool's ids and values (not its English summary)."""
    result = step.result
    if not result.ok:
        if (
            result.error_key
        ):  # the tool's error, in the language; Qwen read the English one
            args = {
                name: plain(value, texts) for name, value in result.error_args.items()
            }
            return texts.get(f"error.{result.error_key}", **args)
        return result.error or ""
    if step.tool == "triangle_from_ssa" and len(result.ids) == 2:
        sides = " / ".join(
            number(result.values[f"{i}.c"], "", texts) for i in result.ids
        )
        return texts.get(
            "result.triangle_from_ssa_two", ids=", ".join(result.ids), c=sides
        )
    obj_id = result.ids[0]
    values = {  # "T1.c" → "c": "6,24"
        key.split(".")[1]: number(value, "", texts)
        for key, value in result.values.items()
        if key.startswith(f"{obj_id}.")
    }
    return texts.get(f"result.{step.tool}", id=obj_id, **(args | values))
