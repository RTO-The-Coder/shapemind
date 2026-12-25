import math

from shapely import Polygon as ShapelyPolygon
from shapely import affinity, box, union_all
from shapely import Point as ShapelyPoint, get_coordinates
from sympy import Point, Polygon, Rational, sqrt

from shapemind.tools.exact import exact_text
from shapemind.tools.result import ToolResult
from shapemind.tools.workspace import Workspace

LIBRARY = (
    "shapely"  # the tool cards show this tag (polygon_area's exact maths is SymPy)
)


def polygon_area(ws: Workspace, points: list[list[float]]) -> ToolResult:
    """Exact area and perimeter of the polygon with these corners, e.g. [[0, 0], [4, 0], [4, 3]]."""
    if len(points) < 3:
        return ToolResult(
            ok=False,
            summary="Invalid input",
            error=f"A polygon needs at least 3 corners, got {len(points)}.",
            error_key="polygon_too_few_points",
            error_args={"count": len(points)},
        )

    corners = [Point(Rational(str(x)), Rational(str(y))) for x, y in points]
    polygon = Polygon(
        *corners
    )  # SymPy gives a Segment or Point if all corners are on one line
    if not isinstance(polygon, Polygon):
        return ToolResult(
            ok=False,
            summary="No such polygon",
            error="All corners lie on one line: there is no area.",
            error_key="polygon_collinear",
        )
    shape = ShapelyPolygon(points)  # Shapely, so compose_shapes can use it
    if not shape.is_valid:  # edges cross each other (a bow-tie): no single area
        return ToolResult(
            ok=False,
            summary="No such polygon",
            error="The edges cross each other: give the corners in order around the shape.",
            error_key="polygon_edges_cross",
        )

    area = abs(polygon.area)  # SymPy's area is negative for clockwise corners
    sid = ws.add("S", shape)

    values = {f"{sid}.area": float(area), f"{sid}.perimeter": float(polygon.perimeter)}
    exact = {}
    for name, expr in {"area": area, "perimeter": polygon.perimeter}.items():
        text = exact_text(expr=expr)
        if text:
            exact[f"{sid}.{name}"] = text

    return ToolResult(
        ok=True,
        summary=f"Polygon {sid} · area ≈ {float(area):.2f}, perimeter ≈ {float(polygon.perimeter):.2f}",
        values=values,
        exact=exact,
        ids=[sid],
    )


def shape_box(
    ws: Workspace,
    width: float,
    height: float,
    x: float | None = None,
    y: float | None = None,
) -> ToolResult:
    """A width × height rectangle with its lower-left corner at (x, y); returns its area."""
    if width <= 0 or height <= 0:
        return ToolResult(
            ok=False,
            summary="Invalid input",
            error="All sizes must be greater than 0.",
            error_key="sizes_positive",
        )

    left, bottom = x or 0, y or 0
    sid = ws.add("S", box(left, bottom, left + width, bottom + height))
    if x is None and y is None:
        ws.unplaced.add(sid)
    area = Rational(str(width)) * Rational(str(height))

    exact = {}
    text = exact_text(expr=area)
    if text:
        exact[f"{sid}.area"] = text

    return ToolResult(
        ok=True,
        summary=f"Rectangle {sid} {width:g} × {height:g} · area ≈ {float(area):.2f}",
        values={f"{sid}.area": float(area)},
        exact=exact,
        ids=[sid],
    )


def _free_spot(shape, wall, holes: list):
    """shape moved to a place inside wall where it touches no other hole; None if there is none."""
    left, bottom, _, _ = shape.bounds
    xs = sorted({wall.bounds[0], *(hole.bounds[2] for hole in holes)})
    ys = sorted({wall.bounds[1], *(hole.bounds[3] for hole in holes)})
    for y in ys:
        for x in xs:
            moved = affinity.translate(shape, xoff=x - left, yoff=y - bottom)
            if wall.covers(moved) and moved.intersection(union_all(holes)).area == 0:
                return moved
    return None


def compose_shapes(ws: Workspace, parts: list[dict]) -> ToolResult:
    """Union of the "add" parts minus the "subtract" parts, e.g. [{"shape_id": "S1", "op": "add"}]."""
    shapes = [i for i in ws.ids() if i.startswith("S")]
    added, subtracted = [], []
    for part in parts:
        shape_id, op = part.get("shape_id"), part.get("op")
        shape = ws.get(shape_id) if shape_id in shapes else None
        if shape is None:
            return ToolResult(
                ok=False,
                summary="Unknown shape",
                error=f"No shape with id '{shape_id}'. Existing shapes: {shapes}",
                error_key="unknown_shape",
                error_args={"shape_id": str(shape_id), "shapes": ", ".join(shapes)},
            )
        if op not in ("add", "subtract"):
            return ToolResult(
                ok=False,
                summary="Invalid input",
                error=f'Unknown op \'{op}\': use "add" or "subtract".',
                error_key="compose_bad_op",
                error_args={"op": str(op)},
            )
        if op == "add" and shape_id in ws.unplaced and added:
            total = union_all(added)
            if (
                shape.intersection(total).area > 0
            ):  # no position given: put it beside the others
                shape = affinity.translate(
                    shape, xoff=total.bounds[2] - shape.bounds[0]
                )
        if op == "subtract" and shape_id in ws.unplaced and added:
            if (
                shape.intersection(union_all(subtracted)).area > 0
            ):  # two windows: not on top of each other
                shape = _free_spot(shape, union_all(added), subtracted) or shape
        (added if op == "add" else subtracted).append(shape)

    if not added:
        return ToolResult(
            ok=False,
            summary="Nothing to add",
            error='At least one part must have op "add".',
            error_key="compose_nothing_to_add",
        )

    result = union_all(added)
    if subtracted:
        result = result.difference(union_all(subtracted))
    if result.is_empty or result.area == 0:
        return ToolResult(
            ok=False,
            summary="Nothing left",
            error="The subtracted parts cover everything: nothing is left.",
            error_key="compose_empty",
        )

    sid = ws.add("S", result)
    used = ", ".join(
        f"{'+' if p['op'] == 'add' else '−'}{p['shape_id']}" for p in parts
    )

    return ToolResult(
        ok=True,
        summary=f"Shape {sid} = {used} · area ≈ {result.area:.2f}",
        values={f"{sid}.area": float(result.area)},
        ids=[sid],
    )


def shape_overlap(ws: Workspace, shape_id_1: str, shape_id_2: str) -> ToolResult:
    """The region that two shapes built earlier have in common."""
    shapes = [i for i in ws.ids() if i.startswith("S")]
    for shape_id in (shape_id_1, shape_id_2):
        if shape_id not in shapes:
            return ToolResult(
                ok=False,
                summary="Unknown shape",
                error=f"No shape with id '{shape_id}'. Existing shapes: {shapes}",
                error_key="unknown_shape",
                error_args={"shape_id": shape_id, "shapes": ", ".join(shapes)},
            )

    common = ws.get(shape_id_1).intersection(ws.get(shape_id_2))
    if common.area == 0:  # apart, or only touching at an edge or corner
        return ToolResult(
            ok=False,
            summary="No overlap",
            error=f"{shape_id_1} and {shape_id_2} do not overlap: the shared area is 0.",
            error_key="no_overlap",
            error_args={"a": shape_id_1, "b": shape_id_2},
        )

    sid = ws.add("S", common)
    return ToolResult(
        ok=True,
        summary=f"Overlap {sid} · area ≈ {common.area:.2f}",
        values={f"{sid}.area": float(common.area)},
        ids=[sid],
    )


def coverage(
    ws: Workspace,
    area_id: str,
    radius: float,
    center_x: float | None = None,
    center_y: float | None = None,
) -> ToolResult:
    """How much of a shape lies outside a circle (a Wi-Fi router, a sprinkler)."""
    shapes = [i for i in ws.ids() if i.startswith("S")]
    if area_id not in shapes:
        return ToolResult(
            ok=False,
            summary="Unknown shape",
            error=f"No shape with id '{area_id}'. Existing shapes: {shapes}",
            error_key="unknown_shape",
            error_args={"shape_id": area_id, "shapes": ", ".join(shapes)},
        )
    if radius <= 0:
        return ToolResult(
            ok=False,
            summary="Invalid input",
            error="Radius and diameter must be greater than 0.",
            error_key="size_positive",
        )

    area = ws.get(area_id)
    middle = area.envelope.centroid  # "in the middle": the LLM must not calculate it
    centre = ShapelyPoint(
        middle.x if center_x is None else center_x,
        middle.y if center_y is None else center_y,
    )
    uncovered = area.difference(
        centre.buffer(radius, quad_segs=256)
    )  # many points: a round circle
    reach = max(
        (centre.distance(ShapelyPoint(p)) for p in get_coordinates(uncovered)),
        default=0,
    )

    sid = ws.add("S", uncovered)
    share = 100 * uncovered.area / area.area
    sizes = {
        "area": uncovered.area,
        "covered": area.area - uncovered.area,
        "percent": share,
        "reach_needed": reach,
    }
    summary = f"Coverage {sid} · not covered ≈ {uncovered.area:.2f} ({share:.1f} %)" + (
        f", radius needed to cover all ≈ {reach:.2f}" if reach else ""
    )
    return ToolResult(
        ok=True,
        summary=summary,
        values={f"{sid}.{n}": float(v) for n, v in sizes.items()},
        ids=[sid],
    )


UNITS = {"mm": 0.001, "cm": 0.01, "m": 1.0}  # size of each unit in metres


def bad_input(error: str, key: str) -> ToolResult:
    return ToolResult(ok=False, summary="Invalid input", error=error, error_key=key)


def round_up(number: float) -> int:
    """Up to a whole piece, ignoring float noise: 132.00000000000003 is 132."""
    return math.ceil(round(number, 9))


def count_pieces(
    ws: Workspace,
    piece_width: float,
    piece_height: float,
    area_id: str | None = None,
    area_value: float | None = None,
    spare_pct: float = 0,
    area_unit: str = "m",
    piece_unit: str = "m",
) -> ToolResult:
    """Estimate from areas how many pieces (tiles) cover an area. Not a real layout."""
    if (area_id is None) == (area_value is None):
        return bad_input(
            "Give exactly one of area_id or area_value.", "pieces_one_area"
        )
    if area_unit not in UNITS or piece_unit not in UNITS:
        return bad_input("Units must be mm, cm or m.", "unknown_unit")
    if area_id is not None:
        if area_id not in ws.ids() or not area_id.startswith("S"):
            return bad_input(f"No shape with id '{area_id}'.", "unknown_area")
        area_value = ws.get(area_id).area
    if min(piece_width, piece_height, area_value) <= 0 or spare_pct < 0:
        return bad_input(
            "Sizes must be above 0 and spare at least 0.", "pieces_positive"
        )

    area = area_value * UNITS[area_unit] ** 2  # both in square metres
    piece = piece_width * piece_height * UNITS[piece_unit] ** 2
    pieces = round_up(area / piece)
    total = round_up(pieces * (1 + spare_pct / 100))
    return ToolResult(
        ok=True,
        summary=f"Estimate from areas, not a layout: {pieces} pieces, "
        f"{total} with {spare_pct:g} % spare (area {area:g} m²)",
        values={"area_m2": area, "pieces": pieces, "pieces_with_spare": total},
        warnings=["Tell the user this is an estimate: cutting may need more pieces."],
    )


def _quad_error(key: str, error: str) -> ToolResult:
    return ToolResult(
        ok=False, summary="No such quadrilateral", error=error, error_key=key
    )


def _quad_type(sq: list, right: bool, par1: bool, par2: bool) -> tuple[str, str]:
    """The most specific name and why. sq: the squared sides ab, bc, cd, da."""
    ab, bc, cd, da = sq
    equal = ab == bc == cd == da
    if right and equal:
        return "square", "4 equal sides and 4 right angles"
    if right:
        return "rectangle", "4 right angles"
    if equal:
        return "rhombus", "4 equal sides"
    if par1 and par2:
        return "parallelogram", "both pairs of opposite sides are parallel"
    if par1 or par2:
        return "trapezoid", f"only {'AB and CD' if par1 else 'BC and DA'} are parallel"
    if (ab == bc and cd == da) or (bc == cd and da == ab):
        return "kite", "two pairs of equal neighbouring sides"
    return "general", "no parallel sides and no matching pairs of sides"


def classify_quadrilateral(ws: Workspace, points: list[list[float]]) -> ToolResult:
    """What shape are these 4 corners, given in order around it?"""
    if len(points) != 4:
        return _quad_error(
            "quad_needs_four", f"A quadrilateral needs 4 corners, got {len(points)}."
        )
    c = [Point(Rational(str(x)), Rational(str(y))) for x, y in points]
    if any(Point.is_collinear(c[i - 1], c[i], c[(i + 1) % 4]) for i in range(4)):
        return _quad_error(
            "quad_collinear", "Three corners lie on one line (or two are the same)."
        )
    shape = ShapelyPolygon(points)
    if not shape.is_valid:
        return _quad_error(
            "polygon_edges_cross",
            "The edges cross: give the corners in order around the shape.",
        )

    e = [
        (c[(i + 1) % 4].x - c[i].x, c[(i + 1) % 4].y - c[i].y) for i in range(4)
    ]  # AB BC CD DA
    cross = lambda u, v: u[0] * v[1] - u[1] * v[0]
    dot = lambda u, v: u[0] * v[0] + u[1] * v[1]
    sq = [dot(v, v) for v in e]
    turn = 1 if shape.exterior.is_ccw else -1
    angles = []
    for i in range(4):  # inside angle, over 180° at a dent
        out, back = e[i], (-e[i - 1][0], -e[i - 1][1])
        angles.append(
            math.degrees(
                math.atan2(float(turn * cross(out, back)), float(dot(out, back)))
            )
            % 360
        )

    right = all(dot(e[i - 1], e[i]) == 0 for i in range(4))
    kind, why = _quad_type(sq, right, cross(e[0], e[2]) == 0, cross(e[1], e[3]) == 0)

    lengths = dict(zip("abcd", map(sqrt, sq)))
    lengths |= {"p": c[0].distance(c[2]), "q": c[1].distance(c[3])}  # diagonals AC, BD
    sid = ws.add("S", shape)
    values = {f"{sid}.{n}": float(v) for n, v in lengths.items()}
    values |= {f"{sid}.{n}": v for n, v in zip("ABCD", angles)}
    values[f"{sid}.is_{kind}"] = 1.0
    exact = {f"{sid}.{n}": t for n, v in lengths.items() if (t := exact_text(expr=v))}

    name = f"{kind} quadrilateral" if kind == "general" else kind
    return ToolResult(
        ok=True,
        summary=f"Quadrilateral {sid} is a {name}: {why}.",
        values=values,
        exact=exact,
        ids=[sid],
    )
