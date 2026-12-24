from sympy import Point, Rational, Triangle, asin, cos, deg, pi, sin

from shapemind.tools.exact import exact_text
from shapemind.tools.result import ToolResult
from shapemind.tools.workspace import Workspace


LIBRARY = "sympy"  # the tool cards show this tag


def triangle_from_sas(
    ws: Workspace, a: float, angle_c_deg: float, b: float
) -> ToolResult:
    """Build a triangle from two sides a, b and the angle C between them (degrees)."""
    if a <= 0 or b <= 0:
        return ToolResult(
            ok=False,
            summary="Invalid input",
            error="Sides must be greater than 0.",
            error_key="sides_positive",
        )
    if not 0 < angle_c_deg < 180:
        return ToolResult(
            ok=False,
            summary="Invalid input",
            error="The angle must be between 0° and 180°.",
            error_key="angle_range",
        )

    # Rational keeps 4.2 exact (21/5) instead of a rounded float
    triangle = Triangle(
        sas=(Rational(str(a)), Rational(str(angle_c_deg)), Rational(str(b)))
    )
    C, A, B = triangle.vertices
    c = A.distance(B)
    tid = ws.add("T", triangle)

    triangle_values = {
        "a": float(a),
        "b": float(b),
        "c": float(c),
        "A": float(deg(triangle.angles[A])),
        "B": float(deg(triangle.angles[B])),
        "C": float(angle_c_deg),
        "area": float(triangle.area),
    }
    values = {f"{tid}.{name}": v for name, v in triangle_values.items()}

    exact = {}
    for name, expr in {"c": c, "area": triangle.area}.items():
        text = exact_text(expr=expr)
        if text:
            exact[f"{tid}.{name}"] = text

    return ToolResult(
        ok=True,
        summary=f"Triangle {tid} created · c ≈ {triangle_values['c']:.2f}",
        values=values,
        exact=exact,
        ids=[tid],
    )


def triangle_from_sss(ws: Workspace, a: float, b: float, c: float) -> ToolResult:
    """Build a triangle from its three sides a, b, c."""
    if a <= 0 or b <= 0 or c <= 0:
        return ToolResult(
            ok=False,
            summary="Invalid input",
            error="Sides must be greater than 0.",
            error_key="sides_positive",
        )

    sides = [Rational(str(x)) for x in (a, b, c)]  # exact, so 1.1 + 2.2 == 3.3 holds
    s1, s2, longest = sorted(sides)
    if s1 + s2 <= longest:
        sign = "=" if s1 + s2 == longest else "<"
        return ToolResult(
            ok=False,
            summary="No such triangle",
            error=f"{float(s1):g} + {float(s2):g} {sign} {float(longest):g}: the two shorter sides must add up to more than the longest.",
            error_key="sss_too_short",
            error_args={
                "s1": float(s1),
                "s2": float(s2),
                "sign": sign,
                "longest": float(longest),
            },
        )

    triangle = Triangle(sss=tuple(sides))
    B, C, A = triangle.vertices  # SymPy's order; keeps side a opposite A
    tid = ws.add("T", triangle)

    triangle_values = {
        "a": float(a),
        "b": float(b),
        "c": float(c),
        "A": float(deg(triangle.angles[A])),
        "B": float(deg(triangle.angles[B])),
        "C": float(deg(triangle.angles[C])),
        "area": float(triangle.area),
    }
    values = {f"{tid}.{name}": v for name, v in triangle_values.items()}

    exact = {}
    text = exact_text(triangle.area)
    if text:
        exact[f"{tid}.area"] = text

    return ToolResult(
        ok=True,
        summary=f"Triangle {tid} created · area ≈ {triangle_values['area']:.2f}",
        values=values,
        exact=exact,
        ids=[tid],
    )


def triangle_from_ssa(
    ws: Workspace, a: float, b: float, angle_a_deg: float
) -> ToolResult:
    """Build 0, 1 or 2 triangles from sides a, b and the angle A opposite side a (degrees)."""
    if a <= 0 or b <= 0:
        return ToolResult(
            ok=False,
            summary="Invalid input",
            error="Sides must be greater than 0.",
            error_key="sides_positive",
        )
    if not 0 < angle_a_deg < 180:
        return ToolResult(
            ok=False,
            summary="Invalid input",
            error="The angle must be between 0° and 180°.",
            error_key="angle_range",
        )

    side_a, side_b, angle_a = (Rational(str(x)) for x in (a, b, angle_a_deg))
    height = side_b * sin(
        angle_a * pi / 180
    )  # shortest distance from C to the ray at A
    sin_b = height / side_a  # exact, e.g. 10·sin(2π/9)/7
    if sin_b > 1:
        return ToolResult(
            ok=False,
            summary="No such triangle",
            values={"solution_count": 0},
            error=f"a = {a:g} is too short: it must be at least b·sin A ≈ {float(height):.2f} to reach the third side.",
            error_key="ssa_a_too_short",
            error_args={"a": a, "height": round(float(height), 2)},
        )

    angle_b1 = deg(asin(sin_b))
    candidates = [angle_b1] if sin_b == 1 else [angle_b1, 180 - angle_b1]
    angles_b = [
        angle for angle in candidates if angle_a + angle < 180
    ]  # C must stay > 0
    if not angles_b:
        return ToolResult(
            ok=False,
            summary="No such triangle",
            values={"solution_count": 0},
            error=f"Angle A = {angle_a_deg:g}° is not acute, so side a must be longer than b = {b:g}.",
            error_key="ssa_angle_not_acute",
            error_args={"angle_a": angle_a_deg, "b": b},
        )

    sin_a, cos_a = sin(angle_a * pi / 180), cos(angle_a * pi / 180)
    corner_a, corner_c = (
        Point(0, 0),
        Point(side_b, 0),
    )  # spec layout: A at origin, C on the x-axis
    values = {"solution_count": float(len(angles_b))}
    exact = {}
    ids = []

    for angle_b in angles_b:
        angle_c = 180 - angle_a - angle_b
        c = side_a * sin(angle_c * pi / 180) / sin_a  # law of sines
        corner_b = Point(c * cos_a, c * sin_a)
        triangle = Triangle(corner_a, corner_c, corner_b)  # anticlockwise, so area > 0
        tid = ws.add("T", triangle)
        ids.append(tid)

        triangle_values = {
            "a": float(a),
            "b": float(b),
            "c": float(c),
            "A": float(angle_a_deg),
            "B": float(angle_b),
            "C": float(angle_c),
            "area": float(triangle.area),
            "B_x": float(corner_b.x),
            "B_y": float(corner_b.y),
        }
        values.update({f"{tid}.{name}": v for name, v in triangle_values.items()})

        for name, expr in {"c": c, "area": triangle.area}.items():
            text = exact_text(expr=expr)
            if text:
                exact[f"{tid}.{name}"] = text

    c_text = " / ".join(f"{values[f'{tid}.c']:.2f}" for tid in ids)
    if len(ids) == 1:
        summary, warnings = f"Triangle {ids[0]} created · c ≈ {c_text}", []
    else:
        summary = f"2 triangles {', '.join(ids)} · c ≈ {c_text}"
        warnings = ["Two triangles fit the data: present both."]

    return ToolResult(
        ok=True,
        summary=summary,
        values=values,
        exact=exact,
        ids=ids,
        warnings=warnings,
    )


def triangle_from_asa(
    ws: Workspace, angle_a_deg: float, c: float, angle_b_deg: float
) -> ToolResult:
    """Build a triangle from angle A, the side c between A and B, and angle B (degrees)."""
    if c <= 0:
        return ToolResult(
            ok=False,
            summary="Invalid input",
            error="Sides must be greater than 0.",
            error_key="sides_positive",
        )

    if angle_a_deg <= 0 or angle_b_deg <= 0:
        return ToolResult(
            ok=False,
            summary="Invalid input",
            error="The angle must be between 0° and 180°.",
            error_key="angle_range",
        )

    angle_a, side_c, angle_b = (Rational(str(x)) for x in (angle_a_deg, c, angle_b_deg))
    total = angle_a + angle_b
    if total >= 180:
        return ToolResult(
            ok=False,
            summary="No such triangle",
            error=f"A + B = {float(total):g}° — the two angles must add up to less than 180°.",
            error_key="asa_angle_sum",
            error_args={"total": float(total)},
        )

    triangle = Triangle(asa=(angle_a, side_c, angle_b))
    A, B, C = triangle.vertices  # SymPy's order: A at (0,0), B at (c,0), C above
    a, b = B.distance(C), A.distance(C)  # a opposite A, b opposite B
    tid = ws.add("T", triangle)

    triangle_values = {
        "a": float(a),
        "b": float(b),
        "c": float(c),
        "A": float(angle_a_deg),
        "B": float(angle_b_deg),
        "C": float(180 - total),
        "area": float(triangle.area),
    }
    values = {f"{tid}.{name}": v for name, v in triangle_values.items()}

    exact = {}
    for name, expr in {"a": a, "b": b, "area": triangle.area}.items():
        text = exact_text(expr=expr)
        if text:
            exact[f"{tid}.{name}"] = text

    return ToolResult(
        ok=True,
        summary=f"Triangle {tid} created · distance from the {angle_a_deg:g}° corner to the third corner = {triangle_values['b']:.2f}; distance from the {angle_b_deg:g}° corner to the third corner = {triangle_values['a']:.2f}",
        values=values,
        exact=exact,
        ids=[tid],
    )


def triangle_from_aas(
    ws: Workspace, angle_a_deg: float, angle_b_deg: float, a: float
) -> ToolResult:
    """Two angles A, B and the side a opposite angle A."""
    if a <= 0:
        return ToolResult(
            ok=False,
            summary="Invalid input",
            error="Sides must be greater than 0.",
            error_key="sides_positive",
        )
    if angle_a_deg <= 0 or angle_b_deg <= 0:
        return ToolResult(
            ok=False,
            summary="Invalid input",
            error="The angle must be between 0° and 180°.",
            error_key="angle_range",
        )

    angle_a, angle_b, side_a = (Rational(str(x)) for x in (angle_a_deg, angle_b_deg, a))
    total = angle_a + angle_b
    if total >= 180:
        return ToolResult(
            ok=False,
            summary="No such triangle",
            error=f"A + B = {float(total):g}° — the two angles must add up to less than 180°.",
            error_key="asa_angle_sum",
            error_args={"total": float(total)},
        )

    angle_c = 180 - total  # now side a has both its angles, B and C
    triangle = Triangle(asa=(angle_b, side_a, angle_c))
    corner_b, corner_c, corner_a = triangle.vertices
    b, c, area = (
        corner_c.distance(corner_a),
        corner_b.distance(corner_a),
        abs(triangle.area),
    )
    tid = ws.add("T", triangle)

    sizes = {
        "a": a,
        "b": b,
        "c": c,
        "A": angle_a,
        "B": angle_b,
        "C": angle_c,
        "area": area,
    }
    values = {f"{tid}.{name}": float(v) for name, v in sizes.items()}
    exact = {
        f"{tid}.{name}": text
        for name in ("b", "c", "area")
        if (text := exact_text(expr=sizes[name]))
    }

    summary = (
        f"Triangle {tid} created · side opposite the {angle_a_deg:g}° angle = {a:g}; "
        f"opposite the {angle_b_deg:g}° angle = {float(b):.2f}; "
        f"opposite the third angle {float(angle_c):g}° = {float(c):.2f}"
    )
    return ToolResult(ok=True, summary=summary, values=values, exact=exact, ids=[tid])


def circumcircle(ws: Workspace, triangle_id: str) -> ToolResult:
    """The circle through all three corners of a triangle built earlier."""
    triangle = ws.get(triangle_id)
    if not isinstance(triangle, Triangle):
        triangles = [i for i in ws.ids() if i.startswith("T")]
        return ToolResult(
            ok=False,
            summary="Unknown triangle",
            error=f"No triangle with id '{triangle_id}'. Existing triangles: {triangles}",
            error_key="unknown_triangle",
            error_args={"triangle_id": triangle_id, "triangles": ", ".join(triangles)},
        )

    circle = triangle.circumcircle
    cid = ws.add("K", circle)

    circle_values = {
        "R": float(circle.radius),
        "center_x": float(circle.center.x),
        "center_y": float(circle.center.y),
    }
    values = {f"{cid}.{name}": v for name, v in circle_values.items()}

    exact = {}
    text = exact_text(circle.radius)
    if text:
        exact[f"{cid}.R"] = text

    return ToolResult(
        ok=True,
        summary=f"Circumcircle {cid} of {triangle_id} · R ≈ {circle_values['R']:.2f}",
        values=values,
        exact=exact,
        ids=[cid],
    )
