from typing import Literal

from pydantic import BaseModel
from pydantic_ai import Agent, NativeOutput
from pydantic_ai.capabilities import PrepareTools
from pydantic_ai.models import Model

Group = Literal["triangles", "circles", "shapes"]
GROUP_TOOLS: dict[Group, set[str]] = {  # a new tool must be added here
    "triangles": {
        "triangle_from_sas",
        "triangle_from_sss",
        "triangle_from_ssa",
        "circumcircle",
    },
    "circles": {"circle_measure", "circle_sector", "circle_chord"},
    "shapes": {"polygon_area", "shape_box", "compose_shapes"},
}

PROMPT = """Say which tool groups are needed to answer the geometry question. Usually one.
triangles: a triangle given by side lengths or angles, and its circumcircle
circles: a circle with a given radius or diameter, its sector or chord
shapes: anything given by corner points (also a triangle), rectangles, areas combined or cut out
If the question gives corner points like (0,0), choose shapes, whatever the shape is called."""


class Route(BaseModel):
    groups: list[Group]


router = Agent(output_type=NativeOutput(Route), system_prompt=PROMPT)


async def route(question: str, model: Model) -> list[Group]:
    """One small call without tools: which tool groups does this question need?"""
    result = await router.run(
        question,
        model=model,
        model_settings={"temperature": 0, "extra_body": {"reasoning_effort": "none"}},
    )
    return result.output.groups


def tools_for(groups: set[str]) -> set[str]:
    return {name for group in groups for name in GROUP_TOOLS[group]}


def groups_of(tools: list[str]) -> set[str]:
    return {group for group, names in GROUP_TOOLS.items() if names & set(tools)}


def only(names: set[str]) -> PrepareTools:
    """Offer Qwen just these tools; no names means all of them."""
    return PrepareTools(
        lambda ctx, defs: [d for d in defs if not names or d.name in names]
    )
