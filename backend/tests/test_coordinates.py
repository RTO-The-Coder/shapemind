from pytest import approx, mark

from shapemind.tools.coordinates import (
    distance_midpoint,
    line_intersection,
    line_through_points,
    point_to_line,
)
from shapemind.tools.workspace import Workspace


def test_distance_and_midpoint():
    result = distance_midpoint(Workspace(), 1, 1, 4, 5)

    assert result.ok
    assert result.ids == ["D1"]
    assert result.values["D1.distance"] == approx(5)
    assert result.values["D1.mid_x"] == approx(2.5)
    assert result.values["D1.mid_y"] == approx(3)
    assert result.exact["D1.distance"] == "5"


def test_distance_with_root_and_midpoint():
    result = distance_midpoint(Workspace(), 2, 4, 6, 8)

    assert result.values["D1.distance"] == approx(5.6569, abs=1e-4)
    assert result.exact["D1.distance"] == "4·√2"
    assert result.values["D1.mid_x"] == approx(4)
    assert result.values["D1.mid_y"] == approx(6)


def test_distance_same_point_is_zero_with_warning():
    result = distance_midpoint(Workspace(), 3, 3, 3, 3)

    assert result.ok
    assert result.values["D1.distance"] == 0
    assert result.warnings


def test_line_through_points():
    result = line_through_points(Workspace(), 0, 0, 2, 6)

    assert result.ok
    assert result.ids == ["L1"]
    assert result.values["L1.slope"] == approx(3)
    assert result.values["L1.intercept"] == approx(0)
    assert result.values["L1.angle"] == approx(71.5651, abs=1e-4)
    assert result.values["L1.length"] == approx(6.3246, abs=1e-4)
    assert result.exact["L1.length"] == "2·√10"
    assert "y = 3·x" in result.summary


def test_vertical_line_has_no_slope():
    result = line_through_points(Workspace(), 2, 1, 2, 5)

    assert result.ok
    assert "L1.slope" not in result.values
    assert result.values["L1.angle"] == approx(90)
    assert "x = 2" in result.summary
    assert result.warnings


@mark.parametrize(
    "points, equation",
    [
        ((0, 2, 1, 1), "y = -x + 2"),
        ((0, -1, 2, 0), "y = 1/2·x - 1"),
        ((0, 4, 3, 4), "y = 4"),
    ],
)
def test_line_equation_text(points, equation):
    assert f": {equation} ·" in line_through_points(Workspace(), *points).summary


def test_negative_slope_angle_is_between_0_and_180():
    result = line_through_points(Workspace(), 0, 2, 1, 1)

    assert result.values["L1.angle"] == approx(135)


def test_line_same_point():
    result = line_through_points(Workspace(), 1, 1, 1, 1)

    assert not result.ok
    assert result.error_key == "line_same_point"


def test_lines_cross_at_a_point_with_the_smaller_angle():
    r = line_intersection(Workspace(), 0, 0, 4, 4, 0, 4, 4, 0)
    assert r.ok and r.ids == ["L1", "L2"]
    assert r.values == approx({"L1.x": 2, "L1.y": 2, "L1.angle": 90})


@mark.parametrize(
    "second, warning",
    [((0, 1, 4, 5), "never meet"), ((1, 1, 3, 3), "same line")],
)
def test_parallel_and_identical_lines_have_no_point(second, warning):
    r = line_intersection(Workspace(), 0, 0, 4, 4, *second)
    assert r.ok and r.values == {"L1.angle": 0.0}
    assert warning in r.warnings[0]


def test_line_intersection_needs_two_different_points():
    r = line_intersection(Workspace(), 0, 0, 4, 4, 1, 1, 1, 1)
    assert not r.ok and r.error_key == "line_same_point"


def test_point_to_line_distance_and_closest_point():
    r = point_to_line(Workspace(), 0, 4, 0, 0, 4, 4)
    assert r.ok and r.ids == ["L1"]
    assert r.values == approx({"L1.distance": 2.828427, "L1.foot_x": 2, "L1.foot_y": 2})
    assert r.exact == {"L1.distance": "2·√2"}


def test_point_on_the_line_has_distance_zero_with_warning():
    r = point_to_line(Workspace(), 3, 3, 0, 0, 4, 4)
    assert r.ok and r.values["L1.distance"] == 0
    assert "on the line" in r.warnings[0]


def test_point_to_line_needs_two_different_line_points():
    r = point_to_line(Workspace(), 0, 4, 1, 1, 1, 1)
    assert not r.ok and r.error_key == "line_same_point"
