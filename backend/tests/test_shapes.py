from pytest import approx, mark

from shapemind.tools.shapes import compose_shapes, polygon_area, shape_box
from shapemind.tools.workspace import Workspace


def test_polygon_area_and_perimeter():
    result = polygon_area(Workspace(), [[0, 0], [4, 0], [4, 3]])

    assert result.ok
    assert result.ids == ["S1"]
    assert result.values["S1.area"] == approx(6)
    assert result.values["S1.perimeter"] == approx(12)
    assert result.exact["S1.area"] == "6"


def test_polygon_clockwise_corners_give_positive_area():
    result = polygon_area(Workspace(), [[0, 0], [4, 3], [4, 0]])

    assert result.values["S1.area"] == approx(6)


@mark.parametrize(
    "points, error_key",
    [
        ([[0, 0], [4, 0]], "polygon_too_few_points"),
        ([[0, 0], [1, 1], [2, 2]], "polygon_collinear"),
        ([[0, 0], [2, 2], [2, 0], [0, 2]], "polygon_edges_cross"),
    ],
)
def test_polygon_errors(points, error_key):
    result = polygon_area(Workspace(), points)

    assert not result.ok
    assert result.error_key == error_key


@mark.parametrize("width, height, area", [(6, 4, 24), (2, 2, 4)])
def test_shape_box_area(width, height, area):
    result = shape_box(Workspace(), width, height)

    assert result.ok
    assert result.ids == ["S1"]
    assert result.values["S1.area"] == approx(area)


def test_shape_box_sizes_positive():
    result = shape_box(Workspace(), 0, 4)

    assert not result.ok
    assert result.error_key == "sizes_positive"


def test_rectangle_with_square_cut_out():
    ws = Workspace()
    shape_box(ws, 6, 4)
    shape_box(ws, 2, 2)
    result = compose_shapes(
        ws, [{"shape_id": "S1", "op": "add"}, {"shape_id": "S2", "op": "subtract"}]
    )

    assert result.ok
    assert result.ids == ["S3"]
    assert result.values["S3.area"] == approx(20)


def test_compose_adds_overlap_only_once():
    ws = Workspace()
    shape_box(ws, 4, 4)
    shape_box(ws, 4, 4, x=2)  # overlaps the first by 2 × 4
    result = compose_shapes(
        ws, [{"shape_id": "S1", "op": "add"}, {"shape_id": "S2", "op": "add"}]
    )

    assert result.values["S3.area"] == approx(24)


def test_compose_with_polygon():
    ws = Workspace()
    shape_box(ws, 4, 3)
    polygon_area(ws, [[0, 0], [4, 0], [4, 3]])
    result = compose_shapes(
        ws, [{"shape_id": "S1", "op": "add"}, {"shape_id": "S2", "op": "subtract"}]
    )

    assert result.values["S3.area"] == approx(6)


def test_compose_unknown_id():
    ws = Workspace()
    shape_box(ws, 6, 4)
    result = compose_shapes(ws, [{"shape_id": "S9", "op": "add"}])

    assert not result.ok
    assert result.error_key == "unknown_shape"
    assert "S9" in result.error


def test_compose_nothing_to_add():
    ws = Workspace()
    shape_box(ws, 6, 4)
    result = compose_shapes(ws, [{"shape_id": "S1", "op": "subtract"}])

    assert not result.ok
    assert result.error_key == "compose_nothing_to_add"


def test_compose_result_empty():
    ws = Workspace()
    shape_box(ws, 2, 2)
    shape_box(ws, 6, 4)
    result = compose_shapes(
        ws, [{"shape_id": "S1", "op": "add"}, {"shape_id": "S2", "op": "subtract"}]
    )

    assert not result.ok
    assert result.error_key == "compose_empty"


def test_compose_bad_op():
    ws = Workspace()
    shape_box(ws, 6, 4)
    result = compose_shapes(ws, [{"shape_id": "S1", "op": "multiply"}])

    assert not result.ok
    assert result.error_key == "compose_bad_op"
