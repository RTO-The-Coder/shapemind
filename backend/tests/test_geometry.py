from pytest import approx

from shapemind.tools.geometry import circumcircle, triangle_from_sas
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

    assert triangle.exact["c"] == "√(39)"
    assert circle.exact["R"] == "√(13)"


def test_invalid_triangle_input():
    assert not triangle_from_sas(Workspace(), -1, 60, 7).ok
    assert not triangle_from_sas(Workspace(), 5, 190, 7).ok


def test_circumcircle_of_unknown_id():
    result = circumcircle(Workspace(), "T9")

    assert not result.ok
    assert "T9" in result.error
