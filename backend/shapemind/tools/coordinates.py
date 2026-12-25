from sympy import Line, Point, Rational, Segment, atan, deg

from shapemind.tools.exact import exact_text
from shapemind.tools.result import ToolResult
from shapemind.tools.workspace import Workspace

LIBRARY = "sympy"  # the tool cards show this tag
SAME_LINE = "The two lines are the same line: every point is shared."


def _points(x1: float, y1: float, x2: float, y2: float) -> tuple[Point, Point]:
    """Two exact points; Rational keeps 0.1 as 1/10 instead of a rounded float."""
    return (
        Point(Rational(str(x1)), Rational(str(y1))),
        Point(Rational(str(x2)), Rational(str(y2))),
    )


def _number(expr) -> str:
    """Exact text if short, else 4 decimals: for the equation y = mx + c."""
    return exact_text(expr) or f"{float(expr):.4f}"


def distance_midpoint(
    ws: Workspace, x1: float, y1: float, x2: float, y2: float
) -> ToolResult:
    """Distance between (x1, y1) and (x2, y2), and the midpoint between them."""
    p1, p2 = _points(x1, y1, x2, y2)
    distance = p1.distance(p2)
    mid = p1.midpoint(p2)
    did = ws.add(
        "D", Segment(p1, p2) if p1 != p2 else p1
    )  # one point: SymPy has no zero segment

    values = {
        f"{did}.distance": float(distance),
        f"{did}.mid_x": float(mid.x),
        f"{did}.mid_y": float(mid.y),
    }
    exact = {}
    text = exact_text(expr=distance)
    if text:
        exact[f"{did}.distance"] = text

    warnings = ["The two points are the same: the distance is 0."] if p1 == p2 else []

    return ToolResult(
        ok=True,
        summary=f"Distance {did} ≈ {float(distance):.2f} · midpoint ({float(mid.x):g}, {float(mid.y):g})",
        values=values,
        exact=exact,
        ids=[did],
        warnings=warnings,
    )


def line_through_points(
    ws: Workspace, x1: float, y1: float, x2: float, y2: float
) -> ToolResult:
    """The line through (x1, y1) and (x2, y2): slope, intercept, angle to the x-axis, equation."""
    p1, p2 = _points(x1, y1, x2, y2)
    if p1 == p2:
        return ToolResult(
            ok=False,
            summary="No such line",
            error="The two points are the same: a line needs two different points.",
            error_key="line_same_point",
        )

    line = Line(p1, p2)
    lid = ws.add("L", line)
    length = p1.distance(p2)
    exact_forms = {"length": length}
    warnings = []

    if p1.x == p2.x:  # vertical: x = k, no slope
        angle = Rational(90)
        equation = f"x = {_number(p1.x)}"
        line_values = {"angle": 90.0, "length": float(length)}
        warnings.append("Vertical line: it has no slope.")
    else:
        slope = (p2.y - p1.y) / (p2.x - p1.x)
        intercept = p1.y - slope * p1.x
        angle = deg(atan(slope))
        if angle < 0:  # angle to the x-axis between 0° and 180°
            angle += 180
        equation = _equation(slope, intercept)
        line_values = {
            "slope": float(slope),
            "intercept": float(intercept),
            "angle": float(angle),
            "length": float(length),
        }
        exact_forms.update(slope=slope, intercept=intercept)

    values = {f"{lid}.{name}": v for name, v in line_values.items()}
    exact = {}
    for name, expr in exact_forms.items():
        text = exact_text(expr=expr)
        if text:
            exact[f"{lid}.{name}"] = text

    return ToolResult(
        ok=True,
        summary=f"Line {lid}: {equation} · angle ≈ {float(angle):.2f}°",
        values=values,
        exact=exact,
        ids=[lid],
        warnings=warnings,
    )


def _equation(slope, intercept) -> str:
    """y = m·x + c, e.g. "y = 3·x", "y = -x + 2", "y = 4"."""
    if slope == 0:
        return f"y = {_number(intercept)}"
    m = {1: "", -1: "-"}.get(slope, f"{_number(slope)}·")
    text = f"y = {m}x"
    if intercept > 0:
        text += f" + {_number(intercept)}"
    elif intercept < 0:
        text += f" - {_number(-intercept)}"
    return text


def line_intersection(
    ws: Workspace,
    x1: float,
    y1: float,
    x2: float,
    y2: float,
    x3: float,
    y3: float,
    x4: float,
    y4: float,
) -> ToolResult:
    """Where the line through points 1 and 2 meets the line through points 3 and 4."""
    p1, p2 = _points(x1, y1, x2, y2)
    p3, p4 = _points(x3, y3, x4, y4)
    if p1 == p2 or p3 == p4:
        return ToolResult(
            ok=False,
            summary="No such line",
            error="The two points are the same: a line needs two different points.",
            error_key="line_same_point",
        )

    first, second = Line(p1, p2), Line(p3, p4)
    a, b = ws.add("L", first), ws.add("L", second)
    values, warnings = {f"{a}.angle": 0.0}, []

    if first.is_parallel(second):
        if first.contains(p3):
            warnings = [SAME_LINE]
        else:
            warnings = ["The lines are parallel: they never meet."]
        summary = f"Lines {a} and {b}: {warnings[0]}"
    else:
        point = first.intersection(second)[0]
        angle = float(deg(first.smallest_angle_between(second)))
        values = {
            f"{a}.x": float(point.x),
            f"{a}.y": float(point.y),
            f"{a}.angle": angle,
        }
        summary = f"Lines {a} and {b} cross at ({float(point.x):g}, {float(point.y):g}) · angle ≈ {angle:.2f}°"

    return ToolResult(
        ok=True, summary=summary, values=values, ids=[a, b], warnings=warnings
    )


def point_to_line(
    ws: Workspace, px: float, py: float, x1: float, y1: float, x2: float, y2: float
) -> ToolResult:
    """Shortest distance from (px, py) to the line through two points, and the closest point."""
    p1, p2 = _points(x1, y1, x2, y2)
    if p1 == p2:
        return ToolResult(
            ok=False,
            summary="No such line",
            error="The two points are the same: a line needs two different points.",
            error_key="line_same_point",
        )

    point, _ = _points(px, py, px, py)
    line = Line(p1, p2)
    lid = ws.add("L", line)
    foot = line.projection(point)  # where the perpendicular from the point lands
    distance = point.distance(foot)

    exact = {}
    text = exact_text(expr=distance)
    if text:
        exact[f"{lid}.distance"] = text

    return ToolResult(
        ok=True,
        summary=f"Distance to line {lid} ≈ {float(distance):.2f} · closest point ({float(foot.x):g}, {float(foot.y):g})",
        values={
            f"{lid}.distance": float(distance),
            f"{lid}.foot_x": float(foot.x),
            f"{lid}.foot_y": float(foot.y),
        },
        exact=exact,
        ids=[lid],
        warnings=["The point is on the line: the distance is 0."]
        if distance == 0
        else [],
    )
