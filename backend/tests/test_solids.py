from pytest import approx, mark

from shapemind.tools.solids import composite_solid, cone, cuboid, cylinder, sphere
from shapemind.tools.workspace import Workspace


def test_cube():
    result = cuboid(Workspace(), 3, 3, 3)

    assert result.ok
    assert result.ids == ["B1"]
    assert result.values["B1.volume"] == approx(27)
    assert result.values["B1.surface"] == approx(54)
    assert result.values["B1.floor_diagonal"] == approx(4.2426, abs=1e-4)
    assert result.values["B1.space_diagonal"] == approx(5.1962, abs=1e-4)
    assert result.exact["B1.floor_diagonal"] == "3·√2"
    assert result.exact["B1.space_diagonal"] == "3·√3"


def test_cylinder():
    result = cylinder(Workspace(), 2, 5)

    assert result.ok
    assert result.values["B1.volume"] == approx(62.8319, abs=1e-4)
    assert result.values["B1.surface"] == approx(87.9646, abs=1e-4)
    assert result.exact["B1.volume"] == "20·π"
    assert result.exact["B1.surface"] == "28·π"


def test_sphere():
    result = sphere(Workspace(), 1)

    assert result.ok
    assert result.values["B1.surface"] == approx(12.5664, abs=1e-4)
    assert result.values["B1.volume"] == approx(4.1888, abs=1e-4)
    assert result.exact["B1.surface"] == "4·π"
    assert result.exact["B1.volume"] == "4·π/3"


@mark.parametrize(
    "tool, sizes",
    [
        (cuboid, (0, 3, 3)),
        (cuboid, (3, -1, 3)),
        (cylinder, (2, 0)),
        (cylinder, (-2, 5)),
        (sphere, (0,)),
        (sphere, (-1,)),
    ],
)
def test_sizes_must_be_positive(tool, sizes):
    result = tool(Workspace(), *sizes)

    assert not result.ok
    assert result.error_key == "sizes_positive"


def test_cone_ice_cream():
    r = cone(Workspace(), 3, 10)
    assert r.ok
    assert r.values["B1.volume"] == approx(94.2478, abs=1e-4)
    assert r.values["B1.slant"] == approx(10.4403, abs=1e-4)
    assert r.values["B1.lateral"] == approx(98.3975, abs=1e-4)
    assert r.values["B1.surface"] == approx(126.6719, abs=1e-4)
    assert r.exact["B1.volume"] == "30·π"


def test_cone_needs_positive_sizes():
    assert cone(Workspace(), 0, 10).error_key == "sizes_positive"


def test_silo_is_cylinder_plus_cone():
    ws = Workspace()
    cylinder(ws, 3, 10)
    cone(ws, 3, 2)
    r = composite_solid(ws, [{"shape_id": "B1", "op": "add"}, {"shape_id": "B2", "op": "add"}])
    assert r.ok and r.ids == ["B3"]
    assert r.values["B3.volume"] == approx(301.5929, abs=1e-4)
    assert r.exact["B3.volume"] == "96·π"


def test_composite_errors():
    ws = Workspace()
    cuboid(ws, 1, 1, 1)
    cuboid(ws, 2, 2, 2)
    assert composite_solid(ws, []).error_key == "composite_no_parts"
    assert composite_solid(ws, [{"shape_id": "B9", "op": "add"}]).error_key == "composite_unknown"
    cut = [{"shape_id": "B1", "op": "add"}, {"shape_id": "B2", "op": "subtract"}]
    assert composite_solid(ws, cut).error_key == "composite_empty"
