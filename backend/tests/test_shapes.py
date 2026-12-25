from pytest import approx, mark

from shapemind.tools.shapes import (
    compose_shapes,
    polygon_area,
    shape_box,
    shape_overlap,
    coverage,
    count_pieces,
    classify_quadrilateral,
)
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


def test_overlap_golden_values():  # spec 3.3: two garden plots
    ws = Workspace()
    shape_box(ws, 8, 5)
    polygon_area(ws, [[4, 2], [12, 2], [6, 9]])

    result = shape_overlap(ws, "S1", "S2")

    assert result.values["S3.area"] == approx(75 / 7)


def test_overlap_errors():
    ws = Workspace()
    shape_box(ws, 2, 2)
    shape_box(ws, 2, 2, x=5)

    assert shape_overlap(ws, "S1", "S2").error_key == "no_overlap"
    assert shape_overlap(ws, "S1", "S9").error_key == "unknown_shape"


def test_coverage_golden_values():  # spec 3.4: Wi-Fi in a 12 × 8 room
    ws = Workspace()
    shape_box(ws, 12, 8)

    result = coverage(ws, "S1", 6)

    assert result.values["S2.area"] == approx(7.683, abs=1e-3)
    assert result.values["S2.percent"] == approx(8.0, abs=0.01)
    assert result.values["S2.reach_needed"] == approx(7.2111, abs=1e-4)


def test_coverage_all_covered():
    ws = Workspace()
    shape_box(ws, 12, 8)

    assert coverage(ws, "S1", 8).values["S2.area"] == 0


def test_compose_places_unplaced_boxes_apart():  # patio: 6 × 4 and 3 × 2 beside it
    ws = Workspace()
    shape_box(ws, 6, 4)
    shape_box(ws, 3, 2)

    result = compose_shapes(ws, [{"shape_id": "S1", "op": "add"}, {"shape_id": "S2", "op": "add"}])

    assert result.values["S3.area"] == approx(30)


def test_compose_cuts_an_unplaced_door_out_of_the_wall():
    ws = Workspace()
    shape_box(ws, 10, 8)
    shape_box(ws, 2, 3)

    result = compose_shapes(ws, [{"shape_id": "S1", "op": "add"}, {"shape_id": "S2", "op": "subtract"}])

    assert result.values["S3.area"] == approx(74)


def test_compose_cuts_two_unplaced_windows():
    ws = Workspace()
    shape_box(ws, 10, 8)
    shape_box(ws, 2, 2)
    shape_box(ws, 2, 2)
    parts = [{"shape_id": "S1", "op": "add"}, {"shape_id": "S2", "op": "subtract"}, {"shape_id": "S3", "op": "subtract"}]

    assert compose_shapes(ws, parts).values["S4.area"] == approx(72)


def test_count_pieces_golden_values():  # spec 3.5: 30 m² floor, 50 × 50 cm tiles, 10 % spare
    result = count_pieces(
        Workspace(), 50, 50, area_value=30, spare_pct=10, piece_unit="cm"
    )

    assert result.values == {"area_m2": 30, "pieces": 120, "pieces_with_spare": 132}


def test_count_pieces_rejects_a_triangle_id():
    ws = Workspace()
    ws.add("T", object())

    result = count_pieces(ws, 1, 1, area_id="T1")

    assert result.error_key == "unknown_area"


@mark.parametrize(
    "points, kind",
    [
        ([[0, 0], [2, 0], [2, 2], [0, 2]], "square"),
        ([[0, 0], [0, 3], [5, 3], [5, 0]], "rectangle"),
        ([[0, 0], [5, 0], [8, 4], [3, 4]], "rhombus"),
        ([[0, 0], [4, 0], [5, 2], [1, 2]], "parallelogram"),
        ([[0, 0], [6, 0], [6.2, 4], [0, 4]], "trapezoid"),
        ([[0, 0], [2, -1], [4, 0], [2, 5]], "kite"),
        ([[0, 0], [4, 0], [5, 3], [0, 4]], "general"),
    ],
)
def test_quadrilateral_gets_its_most_specific_type(points, kind):
    r = classify_quadrilateral(Workspace(), points)
    assert r.ok and r.values[f"S1.is_{kind}"] == 1


def test_quadrilateral_angles_and_diagonals():
    r = classify_quadrilateral(Workspace(), [[0, 0], [6, 0], [6.2, 4], [0, 4]])
    values = [r.values[f"S1.{n}"] for n in "ABCDpq"]
    assert values == approx([90, 92.86, 87.14, 90, 7.376, 7.211], abs=0.01)


@mark.parametrize(
    "points, key",
    [
        ([[0, 0], [4, 4], [4, 0], [0, 4]], "polygon_edges_cross"),
        ([[0, 0], [1, 0], [2, 0], [0, 3]], "quad_collinear"),
        ([[0, 0], [1, 0], [0, 1]], "quad_needs_four"),
    ],
)
def test_bad_corners_give_an_error(points, key):
    r = classify_quadrilateral(Workspace(), points)
    assert not r.ok and r.error_key == key
