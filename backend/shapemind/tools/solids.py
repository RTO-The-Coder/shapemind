from sympy import Rational, pi, sqrt

from shapemind.tools.exact import exact_text
from shapemind.tools.result import ToolResult
from shapemind.tools.workspace import Workspace

LIBRARY = "sympy"  # the tool cards show this tag


def _sizes_error() -> ToolResult:
    return ToolResult(
        ok=False,
        summary="Invalid input",
        error="All sizes must be greater than 0.",
        error_key="sizes_positive",
    )


def _solid_result(
    ws: Workspace, kind: str, sizes: dict, formulas: dict, exact_names: list[str]
) -> ToolResult:
    """Store the solid under B…, name its values B1.volume …, add short exact forms."""
    bid = ws.add("B", {"kind": kind, **sizes})  # no SymPy 3D solid: store its sizes
    solid_values = {**sizes, **formulas}
    values = {f"{bid}.{name}": float(v) for name, v in solid_values.items()}

    exact = {}
    for name in exact_names:
        text = exact_text(expr=formulas[name])
        if text:
            exact[f"{bid}.{name}"] = text

    return ToolResult(
        ok=True,
        summary=f"{kind.capitalize()} {bid} · volume ≈ {values[f'{bid}.volume']:.2f}, surface ≈ {values[f'{bid}.surface']:.2f}",
        values=values,
        exact=exact,
        ids=[bid],
    )


def cuboid(ws: Workspace, l: float, w: float, h: float) -> ToolResult:  # noqa: E741
    """Volume, surface and diagonals of a box with length l, width w, height h."""
    if l <= 0 or w <= 0 or h <= 0:
        return _sizes_error()

    L, W, H = (Rational(str(x)) for x in (l, w, h))
    formulas = {
        "volume": L * W * H,
        "surface": 2 * (L * W + L * H + W * H),
        "floor_diagonal": sqrt(L**2 + W**2),
        "space_diagonal": sqrt(L**2 + W**2 + H**2),
    }
    return _solid_result(ws, "cuboid", {"l": L, "w": W, "h": H}, formulas, list(formulas))


def cylinder(ws: Workspace, r: float, h: float) -> ToolResult:
    """Volume and surface of a cylinder with radius r and height h."""
    if r <= 0 or h <= 0:
        return _sizes_error()

    R, H = Rational(str(r)), Rational(str(h))
    formulas = {"volume": pi * R**2 * H, "surface": 2 * pi * R * (R + H)}
    return _solid_result(ws, "cylinder", {"r": R, "h": H}, formulas, list(formulas))


def sphere(ws: Workspace, r: float) -> ToolResult:
    """Volume and surface of a sphere with radius r."""
    if r <= 0:
        return _sizes_error()

    R = Rational(str(r))
    formulas = {"volume": Rational(4, 3) * pi * R**3, "surface": 4 * pi * R**2}
    return _solid_result(ws, "sphere", {"r": R}, formulas, list(formulas))


def cone(ws: Workspace, r: float, h: float) -> ToolResult:
    """Volume, slant height and surfaces of a cone with base radius r and height h."""
    if r <= 0 or h <= 0:
        return _sizes_error()

    R, H = Rational(str(r)), Rational(str(h))
    slant = sqrt(R**2 + H**2)
    formulas = {
        "volume": pi * R**2 * H / 3,
        "slant": slant,
        "lateral": pi * R * slant,  # the side only, without the base
        "surface": pi * R * (slant + R),  # with the base
    }
    return _solid_result(ws, "cone", {"r": R, "h": H}, formulas, list(formulas))
