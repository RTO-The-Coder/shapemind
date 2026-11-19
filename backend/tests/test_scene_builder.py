import math
import json
import pytest

from shapemind.agent.models import Step
from shapemind.scene.builder import corners, triangle_shapes, circle_shapes, build_scene
from shapemind.tools import geometry
from shapemind.tools.workspace import Workspace


def sides_of(result) -> dict[str, float]:
    return {name: result.values[f"T1.{name}"] for name in ("a", "b", "c")}


def test_sas_corners_match_scenario_1():
    ws = Workspace()
    result = geometry.triangle_from_sas(ws, a=5, angle_c_deg=60, b=7)
    named = corners(ws.get("T1"), sides_of(result))
    assert named["C"] == pytest.approx((0, 0))
    assert named["A"] == pytest.approx((7, 0))
    assert named["B"] == pytest.approx((2.5, 4.330127))


@pytest.mark.parametrize(
    "build",
    [
        lambda ws: geometry.triangle_from_sas(ws, a=5, angle_c_deg=60, b=7),
        lambda ws: geometry.triangle_from_sss(ws, a=3, b=4, c=5),
        lambda ws: geometry.triangle_from_ssa(ws, a=7, b=10, angle_a_deg=40),
        lambda ws: geometry.triangle_from_sss(ws, a=3, b=3, c=3),  # all sides equal
    ],
)
def test_each_corner_is_opposite_its_side(build):
    ws = Workspace()
    sides = sides_of(build(ws))
    named = corners(ws.get("T1"), sides)
    assert math.dist(named["B"], named["C"]) == pytest.approx(sides["a"])
    assert math.dist(named["C"], named["A"]) == pytest.approx(sides["b"])
    assert math.dist(named["A"], named["B"]) == pytest.approx(sides["c"])


def question_1_shapes():
    ws = Workspace()
    result = geometry.triangle_from_sas(ws, a=5, angle_c_deg=60, b=7)
    values = {key.removeprefix("T1."): v for key, v in result.values.items()}
    return {
        shape.id: shape
        for shape in triangle_shapes(
            "T1", corners(ws.get("T1"), sides_of(result)), values, step=1
        )
    }


def test_question_1_triangle_labels():
    shapes = question_1_shapes()
    assert [shapes[f"T1.L{s}"].text for s in "abc"] == ["a = 5", "b = 7", "c = 6.24"]
    assert [shapes[f"T1.angle{n}"].label for n in "ABC"] == ["43.9°", "76.1°", "60°"]
    assert shapes["T1"].vertices == ["T1.A", "T1.B", "T1.C"]


def test_angle_arms_give_the_inner_angle_like_scenario_1():
    shapes = question_1_shapes()
    assert shapes["T1.angleC"].points == ("T1.A", "T1.C", "T1.B")
    assert shapes["T1.angleA"].points == ("T1.B", "T1.A", "T1.C")


def test_question_1_circle():
    shapes = circle_shapes(
        "K1",
        center=(3.5, 0.866),
        radius=3.6056,
        corner_id="T1.B",
        corner=(2.5, 4.33),
        step=2,
    )
    assert [shape.id for shape in shapes] == [
        "K1.O",
        "K1",
        "K1.R",
        "K1.LR",
    ]  # O before anything that uses it
    circle, radius, label = shapes[1], shapes[2], shapes[3]
    assert circle.center == "K1.O" and circle.dashed and circle.role == "secondary"
    assert (radius.from_, radius.to) == ("K1.O", "T1.B")
    assert label.text == "R = 3.61"
    assert all(shape.step == 2 for shape in shapes)


def question_1_steps(ws: Workspace) -> list[Step]:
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


def test_question_1_scene_matches_scenario_1():
    ws = Workspace()
    scene = build_scene(question_1_steps(ws), ws, earlier=[])
    types = [shape.type for shape in scene.objects]
    assert types.count("point") == 4  # A, B, C, O
    assert types.count("angle") == 3
    assert types.count("text") == 4  # a, b, c, R
    assert {"polygon", "circle", "segment"} <= set(types)
    x_min, y_max, x_max, y_min = scene.viewport.bbox
    assert (
        x_min < -0.1 and x_max > 7.1 and y_min < -2.74 and y_max > 4.47
    )  # whole circle visible


def test_circle_of_an_earlier_triangle_draws_the_triangle_again():
    ws = Workspace()
    first, second = question_1_steps(ws)
    second.n = 1  # the follow-up "now draw its circumcircle" has only this call
    scene = build_scene([second], ws, earlier=[first])
    ids = [shape.id for shape in scene.objects]
    assert "T1" in ids and "K1" in ids
    assert ids.index("T1.B") < ids.index("K1.R")  # B exists before the radius uses it


def test_failed_steps_draw_nothing():
    ws = Workspace()
    failed = geometry.triangle_from_sss(ws, a=1, b=2, c=10)
    step = Step(
        n=1,
        tool="triangle_from_sss",
        arguments=json.dumps({"a": 1, "b": 2, "c": 10}),
        result=failed,
    )
    scene = build_scene([step], ws, earlier=[])
    assert scene.objects == [] and scene.viewport.bbox == (-5, 5, 5, -5)


def test_question_5_scene_shares_corners_and_draws_the_construction():
    ws = Workspace()
    result = geometry.triangle_from_ssa(ws, a=7, b=10, angle_a_deg=40)
    step = Step(
        n=1,
        tool="triangle_from_ssa",
        arguments=json.dumps({"a": 7, "b": 10, "angle_a_deg": 40}),
        result=result,
    )
    scene = build_scene([step], ws, earlier=[])
    shapes = {s.id: s for s in scene.objects}
    assert [s.id for s in scene.objects if s.type == "point"] == ["A", "C", "B1", "B2"]
    assert shapes["circle"].radius == 7 and shapes["circle"].dashed
    assert shapes["ray"].dashed
    assert (shapes["T1"].role, shapes["T2"].role) == ("secondary", "primary")
    assert shapes["angA"].label == "40°"


def test_circle_in_the_same_turn_as_two_solutions_uses_the_shared_corner():
    ws = Workspace()
    ssa = geometry.triangle_from_ssa(ws, a=7, b=10, angle_a_deg=40)
    circle = geometry.circumcircle(ws, triangle_id="T2")
    steps = [
        Step(
            n=1,
            tool="triangle_from_ssa",
            arguments=json.dumps({"a": 7, "b": 10, "angle_a_deg": 40}),
            result=ssa,
        ),
        Step(
            n=2,
            tool="circumcircle",
            arguments=json.dumps({"triangle_id": "T2"}),
            result=circle,
        ),
    ]
    scene = build_scene(steps, ws, earlier=[])
    shapes = {s.id: s for s in scene.objects}
    assert shapes["K1.R"].to == "B2"  # the radius goes to T2's shared B point
    assert "B2" in shapes
