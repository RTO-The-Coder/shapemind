from shapemind.agent.language import in_language


def test_german_answer_passes():
    assert in_language(
        "Die fehlende Seite ist c ≈ 6,24 und der Umkreisradius beträgt 3,61.", "de"
    )


def test_english_answer_fails_for_german():
    assert not in_language(
        "The missing side is c ≈ 6.24 and the circumradius is 3.61.", "de"
    )


def test_short_answer_is_not_judged():
    assert in_language("R ≈ 3,61", "fr")
