import json

from shapemind.agent.models import REJECTED, Step
from shapemind.present.cards import ENGLISH, number, quad_type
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


# tools with "one of these" inputs have one text per input
VARIANTS = {
    "count_pieces": ["area_id", "area_value"],
    "circle_measure": ["radius", "diameter"],
    "circle_chord": ["distance_from_centre", "central_angle_deg"],
}


def listed(items: list, texts: Texts) -> str:
    """Corners as "(0; 0), (4; 0)", the parts of a combined shape as "+S1, −S2"."""
    return ", ".join(
        ("+" if i["op"] == "add" else "−") + i["shape_id"]
        if isinstance(i, dict)
        else "(" + "; ".join(plain(v, texts) for v in i) + ")"
        for i in items
    )


def plain(value, texts: Texts):
    """A number as given (2.5, not 2.50) in the language's style; text like "T1" stays as it is."""
    if isinstance(value, (int, float)):
        return f"{value:g}".replace(".", texts.get("number.decimal"))
    if isinstance(value, list):
        return listed(value, texts)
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
    given = [v for v in VARIANTS.get(step.tool, []) if args.get(v) is not None]
    key = f"tool.{step.tool}" + (f"_{given[0]}" if given else "")
    display = texts.get(key, **args)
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
    if step.tool == "count_pieces":  # numbers only, no object id
        counts = {name: number(v, "", texts) for name, v in result.values.items()}
        return texts.get("result.count_pieces", **counts)
    if step.tool == "line_intersection" and f"{result.ids[0]}.x" not in result.values:
        kind = "same" if coordinates.SAME_LINE in result.warnings else "parallel"
        return texts.get(f"result.line_intersection_{kind}")
    if step.tool == "classify_quadrilateral":
        return texts.get("result.classify_quadrilateral", id=result.ids[0], kind=quad_type(step, texts))
    obj_id = result.ids[0]
    values = {  # "T1.c" → "c": "6,24"
        key.split(".")[1]: number(value, "", texts)
        for key, value in result.values.items()
        if key.startswith(f"{obj_id}.")
    }
    return texts.get(f"result.{step.tool}", id=obj_id, **(args | values))
