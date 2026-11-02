from shapemind.agent.models import Step
from shapemind.present.types import ResultCard

# per tool: (label, value names, unit); values are read as "<id>.<name>", e.g. "T1.c"
CARDS = {
    "triangle_from_sas": [
        ("Side c", ["c"], ""),
        ("Angles", ["A", "B", "C"], "°"),
        ("Area", ["area"], ""),
    ],
    "triangle_from_sss": [("Angles", ["A", "B", "C"], "°"), ("Area", ["area"], "")],
    "circumcircle": [("Circumradius", ["R"], "")],
}


def number(value: float, unit: str) -> str:
    """Angles 1 decimal, lengths and areas 2; whole numbers without decimals (60°, not 60.0°)."""
    rounded = round(value, 1 if unit == "°" else 2)
    text = (
        f"{rounded:.0f}"
        if rounded.is_integer()
        else f"{rounded:.{1 if unit == '°' else 2}f}"
    )
    return text + unit


def cards(steps: list[Step]) -> list[ResultCard]:
    """The cards for one turn: only tools that ran and succeeded, in call order."""
    result_cards = []
    for step in steps:
        if not step.result.ok:
            continue
        for obj_id in step.result.ids:
            for label, names, unit in CARDS.get(step.tool, []):
                values = [
                    number(step.result.values[f"{obj_id}.{name}"], unit)
                    for name in names
                ]
                result_cards.append(ResultCard(label=label, value=" · ".join(values)))
    return result_cards
