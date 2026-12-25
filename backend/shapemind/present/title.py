from shapemind.agent.models import Step
from shapemind.present.cards import ENGLISH
from shapemind.present.texts import Texts

TITLE_PARTS = {  # per tool: its title part's key in locales/*.json
    "triangle_from_sas": "title.solve_triangle",
               "triangle_from_asa": "title.solve_triangle",
               "triangle_from_aas": "title.solve_triangle",
    "triangle_from_sss": "title.solve_triangle",
    "triangle_from_ssa": "title.solve_triangle",
    "circumcircle": "title.circumcircle",
    "circle_measure": "title.circle",
    "polygon_area": "title.polygon",
    "shape_box": "title.rectangle",
    "compose_shapes": "title.combined",
    "shape_overlap": "title.overlap",
    "coverage": "title.coverage",
    "count_pieces": "title.pieces",
    "distance_midpoint": "title.distance",
    "line_through_points": "title.line",
    "line_intersection": "title.intersection",
    "point_to_line": "title.point_line",
    "classify_quadrilateral": "title.quadrilateral",
    "cone": "title.cone",
    "composite_solid": "title.composite",
    "cuboid": "title.cuboid",
    "cylinder": "title.cylinder",
    "sphere": "title.sphere",
    "circle_sector": "title.sector",
    "circle_chord": "title.chord",
    "circle_through_points": "title.through_points",
    "circle_tangent_from_point": "title.tangent",
}


def title(steps: list[Step], texts: Texts = ENGLISH) -> str:
    """Title parts of the calls that succeeded, in call order, each once."""
    parts = []
    for step in steps:
        part = TITLE_PARTS.get(step.tool)
        if step.result.ok and part and part not in parts:
            parts.append(part)
    return " + ".join(texts.get(key) for key in parts) or texts.get("title.none")


def subtitle(steps: list[Step], texts: Texts = ENGLISH) -> str:
    """How many tool calls, counting failed and rejected ones too."""
    if not steps:
        return texts.get("subtitle.none")
    return texts.get("subtitle.single") if len(steps) == 1 else texts.get("subtitle.multi")
