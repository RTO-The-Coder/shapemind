import pytest

from shapemind.present import texts
from shapemind.present.texts import Texts, load


def keys(nested: dict, prefix: str = "") -> set[str]:
    """All dotted keys of the nested texts, e.g. "card.side_c"."""
    found = set()
    for name, value in nested.items():
        if isinstance(value, dict):
            found |= keys(value, f"{prefix}{name}.")
        else:
            found.add(f"{prefix}{name}")
    return found


@pytest.mark.parametrize("language", ["de", "fr"])
def test_every_language_has_the_english_keys(language):
    assert keys(load(language)) == keys(load("en"))


def test_get_fills_placeholders():
    text = Texts("fr").get("result.circumcircle", id="K1", triangle_id="T1", R="3,61")
    assert text == "Cercle circonscrit K1 de T1 · R ≈ 3,61"


def test_missing_key_falls_back_to_english(monkeypatch):
    fake = {"en": {"card": {"area": "Area"}}, "de": {"card": {}}}
    monkeypatch.setattr(texts, "load", lambda language: fake[language])
    assert Texts("de").get("card.area") == "Area"


def test_key_missing_in_english_raises():
    with pytest.raises(KeyError):
        Texts("de").get("card.no_such_key")
