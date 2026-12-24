from pytest import approx, mark

from shapemind.tools.circles import (
    circle_chord,
    circle_measure,
    circle_sector,
    circle_tangent_from_point,
    circle_through_points,
)
from shapemind.tools.workspace import Workspace


def test_measure_from_radius():
    result = circle_measure(Workspace(), radius=4)

    assert result.ok
    assert result.ids == ["K1"]
    assert result.values["K1.circumference"] == approx(25.1327, abs=1e-4)
    assert result.values["K1.area"] == approx(50.2655, abs=1e-4)
    assert result.exact["K1.circumference"] == "8·π"
    assert result.exact["K1.area"] == "16·π"


def test_measure_from_diameter_matches_radius():
    from_radius = circle_measure(Workspace(), radius=4)
    from_diameter = circle_measure(Workspace(), diameter=8)

    assert from_diameter.values == from_radius.values
    assert from_diameter.exact == from_radius.exact


@mark.parametrize(
    "radius, diameter, error_key",
    [
        (4, 8, "circle_one_size"),
        (None, None, "circle_one_size"),
        (0, None, "size_positive"),
        (None, -2, "size_positive"),
    ],
)
def test_measure_errors(radius, diameter, error_key):
    result = circle_measure(Workspace(), radius=radius, diameter=diameter)

    assert not result.ok
    assert result.error_key == error_key


def test_sector_arc_and_area():
    result = circle_sector(Workspace(), radius=10, angle_deg=90)

    assert result.ok
    assert result.ids == ["K1"]
    assert result.values["K1.arc"] == approx(15.7080, abs=1e-4)
    assert result.values["K1.sector_area"] == approx(78.5398, abs=1e-4)
    assert result.exact["K1.arc"] == "5·π"
    assert result.exact["K1.sector_area"] == "25·π"


def test_sector_full_circle_is_allowed():
    assert circle_sector(Workspace(), radius=10, angle_deg=360).ok


@mark.parametrize(
    "radius, angle_deg, error_key",
    [
        (0, 90, "size_positive"),
        (10, 0, "sector_angle_range"),
        (10, 361, "sector_angle_range"),
    ],
)
def test_sector_errors(radius, angle_deg, error_key):
    result = circle_sector(Workspace(), radius=radius, angle_deg=angle_deg)

    assert not result.ok
    assert result.error_key == error_key


def test_chord_from_distance():
    result = circle_chord(Workspace(), radius=10, distance_from_centre=6)

    assert result.ok
    assert result.ids == ["K1"]
    assert result.values["K1.chord"] == approx(16)
    assert result.exact["K1.chord"] == "16"


def test_chord_from_angle():
    result = circle_chord(Workspace(), radius=10, central_angle_deg=60)

    assert result.ok
    assert result.values["K1.chord"] == approx(10)
    assert result.exact["K1.chord"] == "10"


@mark.parametrize(
    "radius, distance, angle, error_key",
    [
        (10, 6, 60, "chord_one_input"),
        (10, None, None, "chord_one_input"),
        (0, 6, None, "size_positive"),
        (10, -1, None, "distance_negative"),
        (10, 10, None, "chord_misses"),
        (10, 12, None, "chord_misses"),
        (10, None, 0, "chord_angle_range"),
        (10, None, 360, "chord_angle_range"),
    ],
)
def test_chord_errors(radius, distance, angle, error_key):
    result = circle_chord(
        Workspace(), radius=radius, distance_from_centre=distance, central_angle_deg=angle
    )

    assert not result.ok
    assert result.error_key == error_key


def test_chord_misses_message():
    result = circle_chord(Workspace(), radius=10, distance_from_centre=12)

    assert "12 from the centre" in result.error
    assert "only 10" in result.error


def test_tangent_golden_values():  # spec 2.4: round tower
    result = circle_tangent_from_point(Workspace(), 5, 13)

    assert result.values["K1.tangent_length"] == approx(12)
    assert result.values["K1.visible_angle"] == approx(134.7603, abs=1e-4)
    assert result.values["K1.touch_x"] == approx(1.92308, abs=1e-4)
    assert result.values["K1.touch_y"] == approx(4.61538, abs=1e-4)


def test_tangent_invalid_input():
    assert circle_tangent_from_point(Workspace(), 5, 3).error_key == "point_inside"
    assert circle_tangent_from_point(Workspace(), 0, 3).error_key == "size_positive"


def test_circle_through_points_golden_values():  # spec 2.5: phone mast
    result = circle_through_points(Workspace(), 0, 0, 8, 0, 2, 6)

    assert result.values["K1.center_x"] == approx(4)
    assert result.values["K1.center_y"] == approx(2)
    assert result.values["K1.r"] == approx(4.47214, abs=1e-4)
    assert result.exact["K1.r"] == "2·√5"


def test_circle_through_points_collinear():
    result = circle_through_points(Workspace(), 0, 0, 1, 1, 2, 2)

    assert result.error_key == "points_collinear"
