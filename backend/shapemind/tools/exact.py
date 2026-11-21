import re


def exact_text(expr) -> str | None:
    """Readable exact form like "√39", "35·√3/4" or "16·π", or None if longer than 12 characters."""
    text = str(expr).replace("sqrt", "√").replace("pi", "π").replace("*", "·")
    text = re.sub(
        r"√\((\d+)\)", r"√\1", text
    )  # √(39) → √39; keep brackets around anything else
    return text if len(text) <= 12 else None
