import pytest
import json

from shapemind.agent.models import Step
from shapemind.present.cards import cards, number
from shapemind.present.texts import Texts
from shapemind.tools import geometry
from shapemind.tools.workspace import Workspace


@pytest.mark.parametrize(
    ("language", "expected"), [("en", "43.9°"), ("de", "43,9°"), ("fr", "43,9°")]
)
def test_number_takes_the_decimal_separator_from_the_language(language, expected):
    assert number(43.8979, "°", Texts(language)) == expected


def steps_for_question_1() -> list[Step]:
    ws = Workspace()
    sas = geometry.triangle_from_sas(ws, a=5, angle_c_deg=60, b=7)
    circle = geometry.circumcircle(ws, triangle_id="T1")
    return [
        Step(
            n=1,
            tool="triangle_from_sas",
            arguments=json.dumps({"a": 5, "angle_c_deg": 60, "b": 7}),
            result=sas,
        ),
        Step(
            n=2,
            tool="circumcircle",
            arguments=json.dumps({"triangle_id": "T1"}),
            result=circle,
        ),
    ]


def test_question_1_gives_the_screenshot_cards():
    result = [(card.label, card.value) for card in cards(steps_for_question_1())]
    assert result == [
        ("Side c", "6.24"),
        ("Angles", "43.9° · 76.1° · 60°"),
        ("Area", "15.16"),
        ("Circumradius", "3.61"),
    ]


def test_failed_tool_gives_no_cards():
    ws = Workspace()
    failed = geometry.circumcircle(ws, triangle_id="T9")
    step = Step(
        n=1,
        tool="circumcircle",
        arguments=json.dumps({"triangle_id": "T9"}),
        result=failed,
    )
    assert cards([step]) == []


def test_sss_has_no_side_card():
    result = geometry.triangle_from_sss(Workspace(), a=3, b=4, c=5)
    step = Step(
        n=1,
        tool="triangle_from_sss",
        arguments=json.dumps({"a": 3, "b": 4, "c": 5}),
        result=result,
    )
    assert [card.label for card in cards([step])] == ["Angles", "Area"]


def test_ssa_two_solutions_give_a_count_card_and_one_card_per_triangle():
    result = geometry.triangle_from_ssa(Workspace(), a=7, b=10, angle_a_deg=40)
    step = Step(
        n=1,
        tool="triangle_from_ssa",
        arguments=json.dumps({"a": 7, "b": 10, "angle_a_deg": 40}),
        result=result,
    )
    assert [(card.label, card.value) for card in cards([step])] == [
        ("Solutions", "2"),
        ("Triangle 1", "B 66.7° · c 10.43 · Area 33.53"),
        ("Triangle 2", "B 113.3° · c 4.89 · Area 15.71"),
    ]
