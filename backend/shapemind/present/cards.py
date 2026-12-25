import json

from shapemind.agent.models import Step
from shapemind.present.texts import Texts
from shapemind.present.types import ResultCard

ENGLISH = Texts("en")

# per tool: (label key in locales/*.json, value names, unit); values are read as "<id>.<name>", e.g. "T1.c"
CARDS = {
    "polygon_area": [("card.area", ["area"], ""), ("card.perimeter", ["perimeter"], "")],
    "shape_box": [("card.area", ["area"], "")],
    "compose_shapes": [("card.area", ["area"], "")],
    "shape_overlap": [("card.overlap_area", ["area"], "")],
    "coverage": [
        ("card.not_covered", ["area"], ""),
        ("card.covered", ["covered"], ""),
        ("card.percent", ["percent"], "%"),
        ("card.reach_needed", ["reach_needed"], ""),
    ],
    "distance_midpoint": [
        ("card.distance", ["distance"], ""),
        ("card.midpoint", ["mid_x", "mid_y"], ""),
    ],
    "line_through_points": [
        ("card.slope", ["slope"], ""),
        ("card.intercept", ["intercept"], ""),
        ("card.angle", ["angle"], "°"),
        ("card.length", ["length"], ""),
    ],
    "line_intersection": [
        ("card.crossing_point", ["x", "y"], ""),
        ("card.angle", ["angle"], "°"),
    ],
    "point_to_line": [
        ("card.distance", ["distance"], ""),
        ("card.closest_point", ["foot_x", "foot_y"], ""),
    ],
    "classify_quadrilateral": [
        ("card.angles", ["A", "B", "C", "D"], "°"),
        ("card.diagonals", ["p", "q"], ""),
    ],
    "cone": [
        ("card.volume", ["volume"], ""),
        ("card.slant", ["slant"], ""),
        ("card.side_surface", ["lateral"], ""),
        ("card.surface", ["surface"], ""),
    ],
    "composite_solid": [("card.volume", ["volume"], "")],
    "cuboid": [
        ("card.volume", ["volume"], ""),
        ("card.surface", ["surface"], ""),
        ("card.floor_diagonal", ["floor_diagonal"], ""),
        ("card.space_diagonal", ["space_diagonal"], ""),
    ],
    "cylinder": [("card.volume", ["volume"], ""), ("card.surface", ["surface"], "")],
    "sphere": [("card.volume", ["volume"], ""), ("card.surface", ["surface"], "")],
    "triangle_from_aas": [
        ("card.sides_b_c", ["b", "c"], ""),
        ("card.angles", ["A", "B", "C"], "°"),
        ("card.area", ["area"], ""),
    ],
    "triangle_from_asa": [
        ("card.sides_a_b", ["a", "b"], ""),
        ("card.angles", ["A", "B", "C"], "°"),
        ("card.area", ["area"], ""),
    ],
    "triangle_from_sas": [
        ("card.side_c", ["c"], ""),
        ("card.angles", ["A", "B", "C"], "°"),
        ("card.area", ["area"], ""),
    ],
    "triangle_from_sss": [
        ("card.angles", ["A", "B", "C"], "°"),
        ("card.area", ["area"], ""),
    ],
    "circumcircle": [("card.circumradius", ["R"], "")],
    "circle_tangent_from_point": [
        ("card.radius", ["r"], ""),
        ("card.distance_centre", ["distance"], ""),
        ("card.tangent_length", ["tangent_length"], ""),
        ("card.visible_angle", ["visible_angle"], "°"),
    ],
    "circle_through_points": [
        ("card.centre", ["center_x", "center_y"], ""),
        ("card.radius", ["r"], ""),
    ],
    "circle_chord": [
        ("card.radius", ["r"], ""),
        ("card.chord", ["chord"], ""),
    ],
    "circle_sector": [
        ("card.radius", ["r"], ""),
        ("card.angle", ["angle"], "°"),
        ("card.arc", ["arc"], ""),
        ("card.sector_area", ["sector_area"], ""),
    ],
    "circle_measure": [
        ("card.radius", ["r"], ""),
        ("card.circumference", ["circumference"], ""),
        ("card.area", ["area"], ""),
    ],
}


def number(value: float, unit: str, texts: Texts = ENGLISH) -> str:
    """Angles 1 decimal, lengths and areas 2; whole numbers without decimals (60°, not 60.0°).
    The decimal separator comes from the language's JSON file: 6.24 / 6,24."""
    rounded = round(value, 1 if unit == "°" else 2)
    text = (
        f"{rounded:.0f}"
        if rounded.is_integer()
        else f"{rounded:.{1 if unit == '°' else 2}f}"
    )
    return text.replace(".", texts.get("number.decimal")) + unit


def ssa_cards(step: Step, texts: Texts) -> list[ResultCard]:
    """triangle_from_ssa: how many solutions, then one card per triangle (B, c, area in one line)."""
    values = step.result.values
    count = number(values["solution_count"], "", texts)
    result_cards = [ResultCard(label=texts.get("card.solutions"), value=count)]
    for n, tid in enumerate(step.result.ids, start=1):
        parts = [
            f"B {number(values[f'{tid}.B'], '°', texts)}",
            f"c {number(values[f'{tid}.c'], '', texts)}",
            f"{texts.get('card.area')} {number(values[f'{tid}.area'], '', texts)}",
        ]
        result_cards.append(
            ResultCard(label=texts.get("card.triangle", n=n), value=" · ".join(parts))
        )
    return result_cards


def quad_type(step: Step, texts: Texts) -> str:
    """The type's name in the turn's language, from the value "S1.is_kite"."""
    kind = next(k.split(".is_")[1] for k in step.result.values if ".is_" in k)
    return texts.get(f"quad.{kind}")


def used_shapes(steps: list[Step]) -> set[str]:
    """Shapes that went into a later result, e.g. the wall and door of a combined shape."""
    used: set[str] = set()
    for step in (s for s in steps if s.result.ok and s.tool != "count_pieces"):  # it draws nothing
        args = json.loads(step.arguments)
        used.update(p["shape_id"] for p in args.get("parts", []))
        used.update(args[k] for k in ("shape_id_1", "shape_id_2", "area_id") if k in args)
    return used


PIECE_CARDS = [("card.pieces", "pieces"), ("card.pieces_spare", "pieces_with_spare")]


def cards(steps: list[Step], texts: Texts = ENGLISH) -> list[ResultCard]:
    """The cards for one turn: only tools that ran and succeeded, in call order, in the turn's language."""
    result_cards = []
    used = used_shapes(steps)
    for step in steps:
        if not step.result.ok:
            continue
        if step.tool == "triangle_from_ssa":
            result_cards.extend(ssa_cards(step, texts))
            continue
        if step.tool == "count_pieces":  # numbers only, no object id
            result_cards.extend(
                ResultCard(label=texts.get(label), value=number(step.result.values[name], "", texts))
                for label, name in PIECE_CARDS
            )
            continue
        if step.tool == "classify_quadrilateral":
            result_cards.append(ResultCard(label=texts.get("card.type"), value=quad_type(step, texts)))
        for obj_id in (i for i in step.result.ids if i not in used):
            for label, names, unit in CARDS.get(step.tool, []):
                if not all(f"{obj_id}.{name}" in step.result.values for name in names):
                    continue
                values = [
                    number(step.result.values[f"{obj_id}.{name}"], unit, texts)
                    for name in names
                ]
                result_cards.append(
                    ResultCard(label=texts.get(label), value=" · ".join(values))
                )
    return result_cards
