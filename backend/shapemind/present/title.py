from shapemind.agent.models import Step

TITLE_PARTS = {
    "triangle_from_sas": "Solve a triangle",
    "triangle_from_sss": "Solve a triangle",
    "triangle_from_ssa": "Solve a triangle",
    "circumcircle": "circumcircle",
}


def title(steps: list[Step]) -> str:
    """Title parts of the calls that succeeded, in call order, each once."""
    parts = []
    for step in steps:
        part = TITLE_PARTS.get(step.tool)
        if step.result.ok and part and part not in parts:
            parts.append(part)
    return " + ".join(parts) or "No result"


def subtitle(steps: list[Step]) -> str:
    """How many tool calls, counting failed and rejected ones too."""
    if not steps:
        return "no tool call"
    return "single tool call" if len(steps) == 1 else "multi-step tool chaining"
