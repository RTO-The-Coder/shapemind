from pytest import approx, mark

from shapemind.tools.geometry import (
    circumcircle,
    triangle_from_sas,
    triangle_from_sss,
    triangle_from_ssa,
    triangle_from_aas,
    triangle_from_asa,
)
from shapemind.tools.workspace import Workspace


def test_relay_triangle():
    result = triangle_from_sas(Workspace(), 4.2, 72, 6.5)

    assert result.ok
    assert result.ids == ["T1"]
    assert result.values["T1.c"] == approx(6.5588, abs=1e-4)
    assert result.values["T1.A"] == approx(37.5187, abs=1e-4)
    assert result.values["T1.B"] == approx(70.4813, abs=1e-4)
    assert result.values["T1.area"] == approx(12.9819, abs=1e-4)


def test_relay_circumcircle():
    ws = Workspace()
    triangle_from_sas(ws, 4.2, 72, 6.5)
    result = circumcircle(ws, "T1")

    assert result.ok
    assert result.ids == ["K1"]
    assert result.values["K1.R"] == approx(3.4482, abs=1e-4)


def test_short_exact_forms_are_returned():
    ws = Workspace()
    triangle = triangle_from_sas(ws, 5, 60, 7)
    circle = circumcircle(ws, "T1")

    assert triangle.exact["T1.c"] == "√39"
    assert triangle.exact["T1.area"] == "35·√3/4"
    assert circle.exact["K1.R"] == "√13"


def test_invalid_triangle_input():
    assert not triangle_from_sas(Workspace(), -1, 60, 7).ok
    assert not triangle_from_sas(Workspace(), 5, 190, 7).ok


def test_circumcircle_of_unknown_id():
    result = circumcircle(Workspace(), "T9")

    assert not result.ok
    assert "T9" in result.error


def test_sss_right_triangle():
    result = triangle_from_sss(Workspace(), 3, 4, 5)

    assert result.ok
    assert result.ids == ["T1"]
    assert result.values["T1.area"] == approx(6)
    assert result.values["T1.C"] == approx(90)


@mark.parametrize(
    "a, b, c, area",
    [(20, 21, 29, 210), (33, 56, 65, 924), (2.8, 4.5, 5.3, 6.3)],
)
def test_sss_area(a, b, c, area):
    assert triangle_from_sss(Workspace(), a, b, c).values["T1.area"] == approx(area)


def test_sss_impossible_and_flat_triangles():
    impossible = triangle_from_sss(Workspace(), 1, 2, 10)
    flat = triangle_from_sss(Workspace(), 1, 2, 3)

    assert not impossible.ok
    assert "1 + 2 < 10" in impossible.error
    assert not flat.ok
    assert "1 + 2 = 3" in flat.error


def test_circumcircle_of_sss_triangle():
    ws = Workspace()
    triangle_from_sss(ws, 3, 4, 5)
    result = circumcircle(ws, "T1")

    assert result.ok
    assert result.values["K1.R"] == approx(2.5)


SCENARIO_5 = {  # spec §16.5: a = 7, b = 10, A = 40°
    "T1.B": 66.6742,
    "T1.C": 73.3258,
    "T1.c": 10.4322,
    "T1.area": 33.5283,
    "T1.B_x": 7.9915,
    "T1.B_y": 6.7057,
    "T2.B": 113.3258,
    "T2.C": 26.6742,
    "T2.c": 4.8887,
    "T2.area": 15.7121,
    "T2.B_x": 3.7450,
    "T2.B_y": 3.1424,
}


def test_ssa_two_triangles():
    result = triangle_from_ssa(Workspace(), 7, 10, 40)

    assert result.ok
    assert result.ids == ["T1", "T2"]
    assert result.values["solution_count"] == 2
    assert result.warnings
    for name, expected in SCENARIO_5.items():
        assert result.values[name] == approx(expected=expected, abs=1e-4), name


def test_ssa_one_triangle():
    result = triangle_from_ssa(Workspace(), 12, 10, 40)

    assert result.ids == ["T1"]
    assert result.values["solution_count"] == 1
    assert not result.warnings
    assert result.values["T1.c"] == approx(17.7937, abs=1e-4)


def test_ssa_right_angle_is_one_triangle():
    result = triangle_from_ssa(Workspace(), 5, 10, 30)

    assert result.ids == ["T1"]
    assert result.values["T1.B"] == approx(90)
    assert result.exact["T1.c"] == "5·√3"


def test_ssa_no_triangle():
    too_short = triangle_from_ssa(Workspace(), 3, 10, 40)
    obtuse = triangle_from_ssa(Workspace(), 5, 6, 150)

    assert not too_short.ok
    assert "6.43" in too_short.error
    assert too_short.values["solution_count"] == 0
    assert not obtuse.ok
    assert "not acute" in obtuse.error


def test_ssa_invalid_input():
    assert not triangle_from_ssa(Workspace(), -1, 10, 40).ok
    assert not triangle_from_ssa(Workspace(), 7, 10, 190).ok


def test_asa_golden_values():  # spec S1.3: A = 50°, c = 10, B = 60°
    result = triangle_from_asa(Workspace(), 50, 10, 60)

    assert result.ok
    assert result.ids == ["T1"]
    assert result.values["T1.a"] == approx(8.15207, abs=1e-4)  # opposite the 50° angle
    assert result.values["T1.b"] == approx(9.21605, abs=1e-4)
    assert result.values["T1.C"] == approx(70)
    assert result.values["T1.area"] == approx(35.2995, abs=1e-4)
    assert result.exact == {}  # long sin expressions: decimal only


def test_asa_invalid_input():
    assert triangle_from_asa(Workspace(), 100, 10, 80).error_key == "asa_angle_sum"
    assert triangle_from_asa(Workspace(), 50, 0, 60).error_key == "sides_positive"
    assert triangle_from_asa(Workspace(), -5, 10, 60).error_key == "angle_range"


def test_sss_345_angles():  # spec S1.1
    result = triangle_from_sss(Workspace(), 3, 4, 5)

    assert result.values["T1.A"] == approx(36.8699, abs=1e-4)
    assert result.values["T1.B"] == approx(53.1301, abs=1e-4)


def test_sas_right_angle():  # spec S1.2
    assert triangle_from_sas(Workspace(), 6, 90, 8).values["T1.c"] == approx(10)


def test_aas_golden_values():  # A = 50°, B = 60°, a = 8
    result = triangle_from_aas(Workspace(), 50, 60, 8)

    assert result.ok
    assert result.values["T1.C"] == approx(70)
    assert result.values["T1.b"] == approx(9.04413, abs=1e-4)
    assert result.values["T1.c"] == approx(9.81345, abs=1e-4)
    assert result.values["T1.area"] == approx(33.9948, abs=1e-4)


def test_aas_invalid_input():
    assert triangle_from_aas(Workspace(), 100, 80, 8).error_key == "asa_angle_sum"
    assert triangle_from_aas(Workspace(), 50, 60, 0).error_key == "sides_positive"
    assert triangle_from_aas(Workspace(), -5, 60, 8).error_key == "angle_range"
