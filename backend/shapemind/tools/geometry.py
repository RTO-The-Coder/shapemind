import re

from sympy import Rational, Triangle, deg

from shapemind.tools.result import ToolResult
from shapemind.tools.workspace import Workspace


def exact_text(expr) -> str | None:
    """Readable exact form like "√39" or "35·√3/4", or None if longer than 12 characters."""
    text = str(expr).replace("sqrt", "√").replace("*", "·")
    text = re.sub(
        r"√\((\d+)\)", r"√\1", text
    )  # √(39) → √39; keep brackets around anything else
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
    for name, expr in {"c": c, "area": triangle.area}.items():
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


def triangle_from_sss(ws: Workspace, a: float, b: float, c: float) -> ToolResult:
    """Build a triangle from its three sides a, b, c."""
    if a <= 0 or b <= 0 or c <= 0:
        return ToolResult(
            ok=False, summary="Invalid input", error="Sides must be greater than 0."
        )

    sides = [Rational(str(x)) for x in (a, b, c)]  # exact, so 1.1 + 2.2 == 3.3 holds
    s1, s2, longest = sorted(sides)
    if s1 + s2 <= longest:
        sign = "=" if s1 + s2 == longest else "<"
        return ToolResult(
            ok=False,
            summary="No such triangle",
            error=f"{float(s1):g} + {float(s2):g} {sign} {float(longest):g}: the two shorter sides must add up to more than the longest.",
        )

    triangle = Triangle(sss=tuple(sides))
    B, C, A = triangle.vertices  # SymPy's order; keeps side a opposite A
    tid = ws.add("T", triangle)

    values = {
        "a": float(a),
        "b": float(b),
        "c": float(c),
        "A": float(deg(triangle.angles[A])),
        "B": float(deg(triangle.angles[B])),
        "C": float(deg(triangle.angles[C])),
        "area": float(triangle.area),
    }

    exact = {}
    text = exact_text(triangle.area)
    if text:
        exact["area"] = text

    return ToolResult(
        ok=True,
        summary=f"Triangle {tid} created · area ≈ {values['area']:.2f}",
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
