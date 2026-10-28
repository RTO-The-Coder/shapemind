from pytest import approx, mark

from shapemind.tools.geometry import circumcircle, triangle_from_sas, triangle_from_sss
from shapemind.tools.workspace import Workspace


def test_relay_triangle():
    result = triangle_from_sas(Workspace(), 4.2, 72, 6.5)

    assert result.ok
    assert result.ids == ["T1"]
    assert result.values["c"] == approx(6.5588, abs=1e-4)
    assert result.values["A"] == approx(37.5187, abs=1e-4)
    assert result.values["B"] == approx(70.4813, abs=1e-4)
    assert result.values["area"] == approx(12.9819, abs=1e-4)


def test_relay_circumcircle():
    ws = Workspace()
    triangle_from_sas(ws, 4.2, 72, 6.5)
    result = circumcircle(ws, "T1")

    assert result.ok
    assert result.ids == ["K1"]
    assert result.values["R"] == approx(3.4482, abs=1e-4)


def test_short_exact_forms_are_returned():
    ws = Workspace()
    triangle = triangle_from_sas(ws, 5, 60, 7)
    circle = circumcircle(ws, "T1")

    assert triangle.exact["c"] == "√39"
    assert triangle.exact["area"] == "35·√3/4"
    assert circle.exact["R"] == "√13"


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
    assert result.values["area"] == approx(6)
    assert result.values["C"] == approx(90)


@mark.parametrize(
    "a, b, c, area",
    [(20, 21, 29, 210), (33, 56, 65, 924), (2.8, 4.5, 5.3, 6.3)],
)
def test_sss_area(a, b, c, area):
    assert triangle_from_sss(Workspace(), a, b, c).values["area"] == approx(area)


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
    assert result.values["R"] == approx(2.5)
