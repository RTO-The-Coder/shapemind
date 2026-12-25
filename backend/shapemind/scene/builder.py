import math
import json

from sympy import Triangle, Circle

from shapemind.agent.models import Step
from shapemind.present.cards import ENGLISH, number, used_shapes
from shapemind.scene.types import (
    AngleShape,
    Coord,
    PointShape,
    PolygonShape,
    Shape,
    TextShape,
    CircleShape,
    SegmentShape,
    Viewport,
    Scene,
    RayShape,
    CurveShape,
)
from shapemind.present.texts import Texts
from shapemind.scene.figures import FIGURES, figure_shapes
from shapemind.tools.workspace import Workspace

ANGLE_ROLES = {"A": "secondary", "B": "highlight", "C": "primary"}  # as in scenario1.ts
SIDES = {
    "a": ("B", "C"),
    "b": ("C", "A"),
    "c": ("A", "B"),
}  # each side joins the other two corners

MARGIN = 0.15  # free space around the drawing, as a share of its size


def corners(triangle: Triangle, sides: dict[str, float]) -> dict[str, Coord]:
    """Name SymPy's 3 points: the corner opposite side a is A, opposite b is B, opposite c is C.
    sides is e.g. {"a": 5, "b": 7, "c": 6.24}, taken from the tool's ToolResult."""
    points = [(float(p.x), float(p.y)) for p in triangle.vertices]

    def opposite(point: Coord) -> float:
        """Length of the side between the other two points."""
        p, q = [other for other in points if other != point]
        return math.dist(p, q)

    named: dict[str, Coord] = {}
    left = list(points)  # each point gets one name
    for name in ("A", "B", "C"):
        point = min(left, key=lambda p: abs(opposite(p) - sides[name.lower()]))
        named[name] = point
        left.remove(point)
    return named


def push_out(point: Coord, centre: Coord, distance: float) -> Coord:
    """point moved further away from centre, so a label sits outside the triangle."""
    dx, dy = point[0] - centre[0], point[1] - centre[1]
    length = math.hypot(dx, dy)
    return (point[0] + dx / length * distance, point[1] + dy / length * distance)


def triangle_shapes(
    tid: str,
    named: dict[str, Coord],
    values: dict[str, float],
    step: int,
    texts: Texts = ENGLISH,
) -> list[Shape]:
    """Corners, the triangle, side labels and angle marks. values is e.g. {"a": 5, "A": 43.9, …}."""
    ids = {
        name: f"{tid}.{name}" for name in named
    }  # "T1.A": unique even with two triangles
    shapes: list[Shape] = [
        PointShape(id=ids[name], x=x, y=y, label=name, step=step)
        for name, (x, y) in named.items()
    ]
    shapes.append(
        PolygonShape(id=tid, vertices=[ids["A"], ids["B"], ids["C"]], step=step)
    )

    centre = (
        sum(x for x, _ in named.values()) / 3,
        sum(y for _, y in named.values()) / 3,
    )
    gap = 0.07 * max(
        values[side] for side in SIDES
    )  # label distance grows with the triangle
    for side, (p, q) in SIDES.items():
        middle = ((named[p][0] + named[q][0]) / 2, (named[p][1] + named[q][1]) / 2)
        x, y = push_out(middle, centre, gap)
        text = f"{side} = {number(values[side], '', texts=texts)}"
        shapes.append(TextShape(id=f"{tid}.L{side}", x=x, y=y, text=text, step=step))

    (ax, ay), (bx, by), (cx, cy) = named["A"], named["B"], named["C"]
    anticlockwise = (bx - ax) * (cy - ay) - (by - ay) * (cx - ax) > 0
    for name, (p, q) in {"A": ("B", "C"), "B": ("C", "A"), "C": ("A", "B")}.items():
        arms = (
            (ids[p], ids[q]) if anticlockwise else (ids[q], ids[p])
        )  # inner angle, not the outer
        shapes.append(
            AngleShape(
                id=f"{tid}.angle{name}",
                points=(arms[0], ids[name], arms[1]),
                label=number(values[name], "°", texts=texts),
                role=ANGLE_ROLES[name],
                step=step,
            )
        )
    return shapes


def circle_shapes(
    cid: str,
    center: Coord,
    radius: float,
    corner_id: str,
    corner: Coord,
    step: int,
    texts: Texts = ENGLISH,
) -> list[Shape]:
    """Centre O, the dashed circle, a dashed radius to one corner, and its R label."""
    o = f"{cid}.O"
    (ox, oy), (px, py) = center, corner
    gap = 0.07 * radius  # label sits a little beside the radius line
    label_at = (
        (ox + px) / 2 - (py - oy) / radius * gap,
        (oy + py) / 2 + (px - ox) / radius * gap,
    )
    return [
        PointShape(
            id=o,
            x=ox,
            y=oy,
            label=texts.get("scene.centre"),
            role="secondary",
            step=step,
        ),  # first: others refer to it
        CircleShape(
            id=cid, center=o, radius=radius, role="secondary", dashed=True, step=step
        ),
        SegmentShape(
            id=f"{cid}.R",
            from_=o,
            to=corner_id,
            role="secondary",
            dashed=True,
            step=step,
        ),
        TextShape(
            id=f"{cid}.LR",
            x=label_at[0],
            y=label_at[1],
            text=f"R = {number(radius, '', texts=texts)}",
            role="secondary",
            step=step,
        ),
    ]


def measure_shapes(
    cid: str, radius: float, step: int, texts: Texts = ENGLISH
) -> list[Shape]:
    """A circle on its own: centre O, the circle, and one radius with its r label."""
    o = f"{cid}.o"
    return [
        PointShape(id=o, x=0, y=0, label=texts.get("scene.centre"), step=step),
        CircleShape(id=cid, center=o, radius=radius, step=step),
        SegmentShape(
            id=f"{cid}.R", from_=o, to=(radius, 0), role="secondary", step=step
        ),
        TextShape(
            id=f"{cid}.LR",
            x=radius / 2,
            y=0.07 * radius,
            text=f"r = {number(radius, '', texts=texts)}",
            role="secondary",
            step=step,
        ),
    ]


def chord_shapes(
    cid: str, v: dict[str, float], step: int, texts: Texts = ENGLISH
) -> list[Shape]:
    """A circle with a horizontal chord, a radius to its end, and the distance to it."""
    r, half = v["r"], v["chord"] / 2
    d = v["distance"] if "distance" in v else r * math.cos(math.radians(v["angle"] / 2))
    o = f"{cid}.O"

    def label(name: str, x: float, y: float, text: str) -> TextShape:
        return TextShape(id=f"{cid}.{name}", x=x, y=y, text=text, step=step)

    shapes: list[Shape] = [
        PointShape(id=o, x=0, y=0, step=step),
        label("LO", 0.03 * r, -0.09 * r if d >= 0 else 0.09 * r, texts.get("scene.centre")),
        CircleShape(id=cid, center=o, radius=r, role="construction", step=step),
        SegmentShape(id=f"{cid}.C", from_=(-half, d), to=(half, d), step=step),
        SegmentShape(id=f"{cid}.R", from_=o, to=(half, d), role="secondary", step=step),
        label("LC", 0, d + 0.08 * r, number(v["chord"], "", texts=texts)),
        label("LR", half / 2 + 0.08 * r, d / 2, f"r = {number(r, '', texts=texts)}"),
    ]
    if d:
        shapes.append(
            SegmentShape(id=f"{cid}.D", from_=o, to=(0, d), dashed=True, step=step)
        )
        shapes.append(label("LD", -0.1 * r, d / 2, number(abs(d), "", texts=texts)))
    return shapes


def tangent_shapes(
    cid: str, v: dict[str, float], step: int, texts: Texts = ENGLISH
) -> list[Shape]:
    """A circle, an outside point P and the two tangents from P."""
    r, d, x, y = v["r"], v["distance"], v["touch_x"], v["touch_y"]
    o, p = f"{cid}.O", f"{cid}.P"

    def line(name: str, a, b, **style) -> SegmentShape:
        return SegmentShape(id=f"{cid}.{name}", from_=a, to=b, step=step, **style)

    def label(name: str, at: Coord, text: str) -> TextShape:
        return TextShape(id=f"{cid}.{name}", x=at[0], y=at[1], text=text, step=step)

    return [
        PointShape(id=o, x=0, y=0, label=texts.get("scene.centre"), step=step),
        PointShape(id=p, x=d, y=0, label="P", step=step),
        CircleShape(id=cid, center=o, radius=r, role="construction", step=step),
        line("T1", p, (x, y)),
        line("T2", p, (x, -y)),
        line("R", o, (x, y), role="secondary"),
        line("D", o, p, dashed=True),
        label(
            "LT",
            ((x + d) / 2 + 0.1 * r, y / 2 + 0.1 * r),
            number(v["tangent_length"], "", texts=texts),
        ),
        label(
            "LR",
            (x / 2 - 0.25 * r, y / 2 + 0.05 * r),
            f"r = {number(r, '', texts=texts)}",
        ),
        label("LD", (d / 2, -0.1 * r), number(d, "", texts=texts)),
    ]


def through_shapes(
    cid: str, v: dict[str, float], args: dict, step: int, texts: Texts = ENGLISH
) -> list[Shape]:
    """The circle, its centre, the three given points and one radius."""
    o, cx, cy, r = f"{cid}.O", v["center_x"], v["center_y"], v["r"]
    points = [
        PointShape(
            id=f"{cid}.P{n}", x=args[f"x{n}"], y=args[f"y{n}"], label=f"P{n}", step=step
        )
        for n in (1, 2, 3)
    ]
    return [
        PointShape(id=o, x=cx, y=cy, label=texts.get("scene.centre"), step=step),
        *points,
        CircleShape(id=cid, center=o, radius=r, step=step),
        SegmentShape(
            id=f"{cid}.R", from_=o, to=f"{cid}.P1", role="secondary", step=step
        ),
        TextShape(
            id=f"{cid}.LR",
            x=(cx + points[0].x) / 2,
            y=(cy + points[0].y) / 2 + 0.08 * r,
            text=f"r = {number(r, '', texts=texts)}",
            role="secondary",
            step=step,
        ),
    ]


def viewport(shapes: list[Shape]) -> Viewport:
    """The visible area: every point, label and full circle, plus a margin."""
    points = {
        s.id: (s.x, s.y) for s in shapes if isinstance(s, (PointShape, TextShape))
    }
    xs, ys = [x for x, _ in points.values()], [y for _, y in points.values()]
    for s in shapes:
        if isinstance(s, CurveShape):
            xs += s.xs
            ys += s.ys
        if isinstance(s, SegmentShape):
            for end in (s.from_, s.to):
                if not isinstance(end, str):  # a name means a point, already counted
                    xs.append(end[0])
                    ys.append(end[1])
        if isinstance(s, CircleShape):
            cx, cy = points[s.center] if isinstance(s.center, str) else s.center
            xs += [cx - s.radius, cx + s.radius]
            ys += [cy - s.radius, cy + s.radius]
    if not xs:  # nothing drawn (no tool succeeded)
        return Viewport(bbox=(-5, 5, 5, -5))
    margin = MARGIN * max(max(xs) - min(xs), max(ys) - min(ys))
    return Viewport(
        bbox=(min(xs) - margin, max(ys) + margin, max(xs) + margin, min(ys) - margin)
    )


def values_of(obj_id: str, result) -> dict[str, float]:
    """One object's values without the id prefix: {"T1.c": 6.24} → {"c": 6.24}."""
    return {
        k.removeprefix(f"{obj_id}."): v
        for k, v in result.values.items()
        if k.startswith(f"{obj_id}.")
    }


def build_scene(
    steps: list[Step], workspace: Workspace, earlier: list[Step], texts: Texts = ENGLISH
) -> Scene:
    """The drawing for one turn, from what its successful steps built. earlier: steps of past turns."""
    shapes: list[Shape] = []
    named: dict[str, dict[str, Coord]] = {}  # triangle id → its named corners
    b_point: dict[str, str] = {}  # triangle id → id of its B point, if not "<id>.B"

    def draw_triangle(tid: str, result, step: int) -> None:
        values = values_of(tid, result)
        named[tid] = corners(workspace.get(tid), values)
        shapes.extend(triangle_shapes(tid, named[tid], values, step, texts=texts))

    used = used_shapes(steps)  # parts that a later call draws itself

    for step in (s for s in steps if s.result.ok):
        if step.tool in FIGURES:
            shapes.extend(figure_shapes(step, workspace, used, texts=texts))
            continue
        if step.tool == "triangle_from_ssa" and len(step.result.ids) == 2:
            first, second = step.result.ids
            values = values_of(first, step.result)
            named[first] = corners(workspace.get(first), values)
            named[second] = corners(
                workspace.get(second), values_of(second, step.result)
            )
            b_point.update({first: "B1", second: "B2"})
            shapes.extend(
                ambiguous_shapes(
                    named[first], named[second], values, step.n, texts=texts
                )
            )
            continue
        for obj_id in step.result.ids:
            obj = workspace.get(obj_id)
            if isinstance(obj, Triangle):
                draw_triangle(obj_id, step.result, step.n)
            elif isinstance(obj, Circle) and step.tool == "circumcircle":
                tid = json.loads(step.arguments)["triangle_id"]
                if (
                    tid not in named
                ):  # its triangle is from an earlier turn: draw it again
                    older = next(
                        s
                        for s in reversed(earlier)
                        if s.result.ok and tid in s.result.ids
                    )
                    draw_triangle(tid, older.result, step.n)
                values = values_of(obj_id, step.result)
                center = (values["center_x"], values["center_y"])
                shapes.extend(
                    circle_shapes(
                        obj_id,
                        center,
                        values["R"],
                        b_point.get(tid, f"{tid}.B"),
                        named[tid]["B"],
                        step.n,
                        texts=texts,
                    )
                )
            elif isinstance(obj, Circle) and step.tool == "circle_measure":
                r = values_of(obj_id, step.result)["r"]
                shapes.extend(measure_shapes(obj_id, r, step.n, texts=texts))
            elif isinstance(obj, Circle) and step.tool == "circle_sector":
                v = values_of(obj_id, step.result)
                shapes.extend(
                    sector_shapes(obj_id, v["r"], v["angle"], step.n, texts=texts)
                )
            elif isinstance(obj, Circle) and step.tool == "circle_chord":
                v = values_of(obj_id, step.result)
                shapes.extend(chord_shapes(obj_id, v, step.n, texts=texts))
            elif isinstance(obj, Circle) and step.tool == "circle_tangent_from_point":
                v = values_of(obj_id, step.result)
                shapes.extend(tangent_shapes(obj_id, v, step.n, texts=texts))
            elif isinstance(obj, Circle) and step.tool == "circle_through_points":
                v, args = values_of(obj_id, step.result), json.loads(step.arguments)
                shapes.extend(through_shapes(obj_id, v, args, step.n, texts=texts))
    return Scene(viewport=viewport(shapes), objects=shapes)


def sector_shapes(
    cid: str, r: float, angle: float, step: int, texts: Texts = ENGLISH
) -> list[Shape]:
    """A dashed circle with the sector's outline: centre → arc → centre."""
    o = f"{cid}.O"
    turns = [math.radians(angle * i / 60) for i in range(61)]
    rest = [math.radians(angle + (360 - angle) * i / 60) for i in range(61)]
    half = math.radians(angle / 2)
    return [
        PointShape(id=o, x=0, y=0, label=texts.get("scene.centre"), step=step),
        CurveShape(
            id=f"{cid}.rest",
            xs=[r * math.cos(t) for t in rest],
            ys=[r * math.sin(t) for t in rest],
            role="construction",
            dashed=True,
            step=step,
        ),
        CurveShape(
            id=f"{cid}.S",
            xs=[0, *(r * math.cos(t) for t in turns), 0],
            ys=[0, *(r * math.sin(t) for t in turns), 0],
            step=step,
        ),
        TextShape(
            id=f"{cid}.LR",
            x=r / 2,
            y=-0.08 * r,
            step=step,
            text=f"r = {number(r, '', texts=texts)}",
        ),
        TextShape(
            id=f"{cid}.LA",
            x=0.2 * r * math.cos(half),
            y=0.2 * r * math.sin(half),
            text=number(angle, "°", texts=texts),
            step=step,
        ),
    ]


def ambiguous_shapes(
    first: dict[str, Coord],
    second: dict[str, Coord],
    values: dict[str, float],
    step: int,
    texts: Texts = ENGLISH,
) -> list[Shape]:
    """Question 5: two triangles that share corners A and C.
    first / second: named corners of T1 and T2. values: a, b, A (the same in both triangles)."""
    (ax, ay), angle = first["A"], math.radians(values["A"])
    (cx, cy), (b1x, b1y), (b2x, b2y) = first["C"], first["B"], second["B"]
    gap = 0.07 * values["b"]  # label distance, as in triangle_shapes
    a1 = push_out(((b1x + cx) / 2, (b1y + cy) / 2), (ax, ay), gap)
    a2 = push_out(((b2x + cx) / 2, (b2y + cy) / 2), (ax, ay), gap)
    side_a = f"a = {number(values['a'], '', texts=texts)}"
    side_b = f"b = {number(values['b'], '', texts=texts)}"
    return [
        PointShape(id="A", x=ax, y=ay, label="A", step=step),
        PointShape(id="C", x=first["C"][0], y=first["C"][1], label="C", step=step),
        PointShape(
            id="B1",
            x=first["B"][0],
            y=first["B"][1],
            label="B₁",
            role="secondary",
            step=step,
        ),
        PointShape(id="B2", x=second["B"][0], y=second["B"][1], label="B₂", step=step),
        RayShape(
            id="ray",
            from_="A",
            through=(ax + math.cos(angle), ay + math.sin(angle)),
            role="construction",
            dashed=True,
            step=step,
        ),
        CircleShape(
            id="circle",
            center="C",
            radius=values["a"],
            role="construction",
            dashed=True,
            step=step,
        ),
        PolygonShape(id="T1", vertices=["A", "B1", "C"], role="secondary", step=step),
        PolygonShape(id="T2", vertices=["A", "B2", "C"], step=step),
        AngleShape(
            id="angA",
            points=("C", "A", "B1"),
            label=number(values["A"], "°", texts=texts),
            step=step,
        ),
        TextShape(id="Lb", x=(ax + cx) / 2, y=ay - gap, text=side_b, step=step),
        TextShape(id="La1", x=a1[0], y=a1[1], text=side_a, role="secondary", step=step),
        TextShape(id="La2", x=a2[0], y=a2[1], text=side_a, step=step),
    ]
