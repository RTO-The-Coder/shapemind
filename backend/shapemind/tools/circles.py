from sympy import Circle, Point, Rational, pi, sin, sqrt

from shapemind.tools.exact import exact_text
from shapemind.tools.result import ToolResult
from shapemind.tools.workspace import Workspace

LIBRARY = "sympy"  # the tool cards show this tag


def circle_measure(
    ws: Workspace, radius: float | None = None, diameter: float | None = None
) -> ToolResult:
    """Circumference and area of a circle, from its radius or its diameter."""
    if (radius is None) == (diameter is None):
        return ToolResult(
            ok=False,
            summary="Invalid input",
            error="Give exactly one size: the radius or the diameter.",
            error_key="circle_one_size",
        )
    if (radius if radius is not None else diameter) <= 0:
        return ToolResult(
            ok=False,
            summary="Invalid input",
            error="Radius and diameter must be greater than 0.",
            error_key="size_positive",
        )

    r = Rational(str(radius)) if radius is not None else Rational(str(diameter)) / 2
    circle = Circle(Point(0, 0), r)  # no centre given: put it at the origin
    cid = ws.add("K", circle)

    circle_values = {
        "r": float(r),
        "d": float(2 * r),
        "circumference": float(circle.circumference),
        "area": float(circle.area),
    }
    values = {f"{cid}.{name}": v for name, v in circle_values.items()}

    exact = {}
    for name, expr in {
        "circumference": circle.circumference,
        "area": circle.area,
    }.items():
        text = exact_text(expr=expr)
        if text:
            exact[f"{cid}.{name}"] = text

    return ToolResult(
        ok=True,
        summary=f"Circle {cid} · circumference ≈ {circle_values['circumference']:.2f}, area ≈ {circle_values['area']:.2f}",
        values=values,
        exact=exact,
        ids=[cid],
    )


def circle_sector(ws: Workspace, radius: float, angle_deg: float) -> ToolResult:
    """Arc length and sector area for a centre angle (degrees) in a circle of radius r."""
    if radius <= 0:
        return ToolResult(
            ok=False,
            summary="Invalid input",
            error="Radius and diameter must be greater than 0.",
            error_key="size_positive",
        )
    if not 0 < angle_deg <= 360:
        return ToolResult(
            ok=False,
            summary="Invalid input",
            error="The angle must be more than 0° and at most 360°.",
            error_key="sector_angle_range",
        )

    r, angle = Rational(str(radius)), Rational(str(angle_deg))
    circle = Circle(Point(0, 0), r)
    cid = ws.add("K", circle)
    share = angle / 360  # the part of the full circle
    arc, sector_area = share * circle.circumference, share * circle.area

    circle_values = {
        "r": float(r),
        "angle": float(angle),
        "arc": float(arc),
        "sector_area": float(sector_area),
    }
    values = {f"{cid}.{name}": v for name, v in circle_values.items()}

    exact = {}
    for name, expr in {"arc": arc, "sector_area": sector_area}.items():
        text = exact_text(expr=expr)
        if text:
            exact[f"{cid}.{name}"] = text

    return ToolResult(
        ok=True,
        summary=f"Sector of circle {cid} · arc ≈ {circle_values['arc']:.2f}, area ≈ {circle_values['sector_area']:.2f}",
        values=values,
        exact=exact,
        ids=[cid],
    )


def circle_chord(
    ws: Workspace,
    radius: float,
    distance_from_centre: float | None = None,
    central_angle_deg: float | None = None,
) -> ToolResult:
    """Chord length from its distance to the centre, or from its centre angle (degrees)."""
    if (distance_from_centre is None) == (central_angle_deg is None):
        return ToolResult(
            ok=False,
            summary="Invalid input",
            error="Give exactly one: the distance from the centre or the centre angle.",
            error_key="chord_one_input",
        )
    if radius <= 0:
        return ToolResult(
            ok=False,
            summary="Invalid input",
            error="Radius and diameter must be greater than 0.",
            error_key="size_positive",
        )
    if distance_from_centre is not None and distance_from_centre < 0:
        return ToolResult(
            ok=False,
            summary="Invalid input",
            error="The distance from the centre cannot be negative.",
            error_key="distance_negative",
        )
    if distance_from_centre is not None and distance_from_centre >= radius:
        return ToolResult(
            ok=False,
            summary="No chord",
            error=f"The line is {distance_from_centre:g} from the centre, the radius is only {radius:g}: it misses the circle (or only touches it).",
            error_key="chord_misses",
            error_args={"d": distance_from_centre, "r": radius},
        )
    if central_angle_deg is not None and not 0 < central_angle_deg < 360:
        return ToolResult(
            ok=False,
            summary="Invalid input",
            error="The angle must be more than 0° and less than 360°.",
            error_key="chord_angle_range",
        )

    r = Rational(str(radius))
    if distance_from_centre is not None:
        d = Rational(str(distance_from_centre))
        chord = 2 * sqrt(r**2 - d**2)  # half chord, d and r form a right triangle
        given = {"distance": float(d)}
    else:
        angle = Rational(str(central_angle_deg))
        chord = 2 * r * sin(angle * pi / 360)  # sin(θ/2), θ/2 in radians
        given = {"angle": float(angle)}

    circle = Circle(Point(0, 0), r)
    cid = ws.add("K", circle)

    circle_values = {"r": float(r), **given, "chord": float(chord)}
    values = {f"{cid}.{name}": v for name, v in circle_values.items()}

    exact = {}
    text = exact_text(expr=chord)
    if text:
        exact[f"{cid}.chord"] = text

    return ToolResult(
        ok=True,
        summary=f"Chord in circle {cid} · length ≈ {circle_values['chord']:.2f}",
        values=values,
        exact=exact,
        ids=[cid],
    )
