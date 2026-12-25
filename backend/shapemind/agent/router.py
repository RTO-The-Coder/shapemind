from typing import Literal

from pydantic import BaseModel
from pydantic_ai import Agent, NativeOutput
from pydantic_ai.capabilities import PrepareTools
from pydantic_ai.models import Model

Group = Literal["triangles", "circles", "shapes", "coordinates", "solids"]
GROUP_TOOLS: dict[Group, set[str]] = {  # a new tool must be added here
    "triangles": {
        "triangle_from_sas",
        "triangle_from_sss",
        "triangle_from_asa",
        "triangle_from_aas",
        "triangle_from_ssa",
        "circumcircle",
    },
    "circles": {"circle_measure", "circle_sector", "circle_chord", "circle_tangent_from_point", "circle_through_points"},
    "shapes": {"polygon_area", "shape_box", "compose_shapes", "shape_overlap", "coverage", "count_pieces", "classify_quadrilateral"},
    "coordinates": {"distance_midpoint", "line_through_points", "line_intersection", "point_to_line"},
    "solids": {"cuboid", "cylinder", "sphere", "cone", "composite_solid"},
}

PROMPT = """Say which tool groups are needed to answer the geometry question. Usually one.
triangles: a triangle given by side lengths or angles, and its circumcircle
circles: a flat circle (never a sphere or ball): from its radius or diameter, its sector, chord or tangent; or the circle (or spot) equally far from three points
shapes: a shape given by corner points (also a triangle), which kind of four-sided shape some corners make, rectangles, areas combined, cut out or overlapping, or how much of an area a router or sprinkler reaches, or how many tiles or pieces cover an area
coordinates: the distance, midpoint or straight line between two points, where two lines cross, or how far a point is from a line (never a circle)
solids: 3D bodies such as a box, room, tank, can, cylinder, cone, silo, ball, sphere or globe, also several combined: volume, surface area, diagonals
If the points are corners of a shape, choose shapes, whatever the shape is called."""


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
