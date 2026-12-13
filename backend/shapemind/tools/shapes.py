from shapely import Polygon as ShapelyPolygon
from shapely import box, union_all
from sympy import Point, Polygon, Rational

from shapemind.tools.exact import exact_text
from shapemind.tools.result import ToolResult
from shapemind.tools.workspace import Workspace

LIBRARY = "shapely"  # the tool cards show this tag (polygon_area's exact maths is SymPy)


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
    polygon = Polygon(*corners)  # SymPy gives a Segment or Point if all corners are on one line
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
    ws: Workspace, width: float, height: float, x: float = 0, y: float = 0
) -> ToolResult:
    """A width × height rectangle with its lower-left corner at (x, y); returns its area."""
    if width <= 0 or height <= 0:
        return ToolResult(
            ok=False,
            summary="Invalid input",
            error="All sizes must be greater than 0.",
            error_key="sizes_positive",
        )

    sid = ws.add("S", box(x, y, x + width, y + height))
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
                error=f"Unknown op '{op}': use \"add\" or \"subtract\".",
                error_key="compose_bad_op",
                error_args={"op": str(op)},
            )
        (added if op == "add" else subtracted).append(shape)

    if not added:
        return ToolResult(
            ok=False,
            summary="Nothing to add",
            error="At least one part must have op \"add\".",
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
    used = ", ".join(f"{'+' if p['op'] == 'add' else '−'}{p['shape_id']}" for p in parts)

    return ToolResult(
        ok=True,
        summary=f"Shape {sid} = {used} · area ≈ {result.area:.2f}",
        values={f"{sid}.area": float(result.area)},
        ids=[sid],
    )
