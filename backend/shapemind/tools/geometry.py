from sympy import Rational, Triangle, deg

from shapemind.tools.result import ToolResult
from shapemind.tools.workspace import Workspace


def exact_text(expr) -> str | None:
    """Readable exact form like "√(39)", or None if longer than 12 characters."""
    text = str(expr).replace("sqrt", "√").replace("*", "·")
    return text if len(text) <= 12 else None


def triangle_from_sas(
    ws: Workspace, a: float, angle_c_deg: float, b: float
) -> ToolResult:
    """Build a triangle from two sides a, b and the angle C between them (degrees)."""
    if a <= 0 or b <= 0:
        return ToolResult(
            ok=False, summary="Invalid input", error="Sides must be greater than 0."
        )
    if not 0 < angle_c_deg < 180:
        return ToolResult(
            ok=False,
            summary="Invalid input",
            error="The angle must be between 0° and 180°.",
        )

    # Rational keeps 4.2 exact (21/5) instead of a rounded float
    triangle = Triangle(
        sas=(Rational(str(a)), Rational(str(angle_c_deg)), Rational(str(b)))
    )
    C, A, B = triangle.vertices
    c = A.distance(B)
    tid = ws.add("T", triangle)

    values = {
        "a": float(a),
        "b": float(b),
        "c": float(c),
        "A": float(deg(triangle.angles[A])),
        "B": float(deg(triangle.angles[B])),
        "C": float(angle_c_deg),
        "area": float(triangle.area),
    }

    exact = {}
    for name, expr in {"c": c, "aree": triangle.area}.items():
        text = exact_text(expr=expr)
        if text:
            exact[name] = text

    return ToolResult(
        ok=True,
        summary=f"Triangle {tid} created · c ≈ {values['c']:.2f}",
        values=values,
        exact=exact,
        ids=[tid],
    )


def circumcircle(ws: Workspace, triangle_id: str) -> ToolResult:
    """The circle through all three corners of a triangle built earlier."""
    triangle = ws.get(triangle_id)
    if not isinstance(triangle, Triangle):
        triangles = [i for i in ws.ids() if i.startswith("T")]
        return ToolResult(
            ok=False,
            summary="Unknown triangle",
            error=f"No triangle with id '{triangle_id}'. Existing triangles: {triangles}",
        )

    circle = triangle.circumcircle
    cid = ws.add("K", circle)

    values = {
        "R": float(circle.radius),
        "center_x": float(circle.center.x),
        "center_y": float(circle.center.y),
    }

    exact = {}
    text = exact_text(circle.radius)
    if text:
        exact["R"] = text

    return ToolResult(
        ok=True,
        summary=f"Circumcircle {cid} of {triangle_id} · R ≈ {values['R']:.2f}",
        values=values,
        exact=exact,
        ids=[cid],
    )
