import json
from functools import cache
from pathlib import Path
from typing import Literal

Language = Literal["en", "de", "fr"]

LOCALES = Path(__file__).parent / "locales"  # en.json, de.json, fr.json


@cache
def load(language: Language) -> dict:
    """The nested texts of one language, read from its JSON file once."""
    with open(LOCALES / f"{language}.json", encoding="utf-8") as file:
        return json.load(file)


def lookup(texts: dict, key: str) -> str | None:
    """Follow a dotted key like "card.side_c" through the nested texts; None if missing."""
    node = texts
    for part in key.split("."):
        if not isinstance(node, dict) or part not in node:
            return None
        node = node[part]
    return node if isinstance(node, str) else None


class Texts:
    """The visible texts of one conversation, in its language (English if a key is missing)."""

    def __init__(self, language: Language):
        self.language = language

    def get(self, key: str, **values) -> str:
        """The text for key, with {placeholders} filled from values."""
        text = lookup(load(self.language), key) or lookup(load("en"), key)
        if text is None:
            raise KeyError(f"No text for '{key}' in en.json")
        return text.format(**values)
