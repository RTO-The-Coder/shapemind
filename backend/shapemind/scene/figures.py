"""Drawings for shapes (Shapely), points, lines and solids. Triangles and circles are in builder.py."""

import json
import math

from shapely import get_coordinates

from shapemind.agent.models import Step
from shapemind.present.cards import ENGLISH, number
from shapemind.present.texts import Texts
from shapemind.scene.types import (
    CircleShape,
    Coord,
    CurveShape,
    LineShape,
    PointShape,
    SegmentShape,
    Shape,
    TextShape,
)
from shapemind.tools.workspace import Workspace


def text_at(sid: str, name: str, at: Coord, text: str, step: int) -> TextShape:
    """A label at a fixed place; the id is e.g. "S1.w"."""
    return TextShape(id=f"{sid}.{name}", x=at[0], y=at[1], text=text, step=step)


def curve(sid: str, name: str, points: list, step: int, **style) -> CurveShape:
    """A line through many points, drawn without showing the points."""
    xs, ys = [float(x) for x, _ in points], [float(y) for _, y in points]
    return CurveShape(id=f"{sid}.{name}", xs=xs, ys=ys, step=step, **style)


def outline(sid: str, geometry, step: int, **style) -> list[Shape]:
    """Every edge of a Shapely shape, holes and separate pieces included."""
    pieces = getattr(geometry, "geoms", [geometry])
    rings = [
        r for p in pieces if hasattr(p, "exterior") for r in (p.exterior, *p.interiors)
    ]
    return [
        curve(sid, f"r{n}", get_coordinates(r), step, **style)
        for n, r in enumerate(rings)
    ]


def polygon_figure(sid: str, geometry, step: int, names: str = "") -> list[Shape]:
    """The outline with its corners named P1, P2, … or by the given letters."""
    corners = get_coordinates(geometry.exterior)[:-1]  # the last one repeats the first
    points = [
        PointShape(id=f"{sid}.P{n}", x=x, y=y, label=names[n - 1] if names else f"P{n}", step=step)
        for n, (x, y) in enumerate(corners, start=1)
    ]
    return [*points, *outline(sid, geometry, step)]


def box_figure(sid: str, geometry, step: int, texts: Texts) -> list[Shape]:
    """The rectangle with its width below and its height on the left."""
    left, bottom, right, top = geometry.bounds
    gap = 0.07 * max(right - left, top - bottom)  # labels sit a little outside
    width, height = number(right - left, "", texts), number(top - bottom, "", texts)
    return [
        *outline(sid, geometry, step),
        text_at(sid, "w", ((left + right) / 2, bottom - gap), width, step),
        text_at(sid, "h", (left - gap, (bottom + top) / 2), height, step),
    ]


def coverage_figure(
    sid: str, geometry, args: dict, ws: Workspace, step: int
) -> list[Shape]:
    """The area dashed, the circle that reaches into it, and the part it does not reach."""
    area = ws.get(args["area_id"])
    middle = area.envelope.centroid  # the same default centre as the tool
    cx, cy = args.get("center_x"), args.get("center_y")
    x = middle.x if cx is None else float(cx)
    y = middle.y if cy is None else float(cy)
    return [
        *outline(args["area_id"], area, step, role="construction", dashed=True),
        PointShape(id=f"{sid}.O", x=x, y=y, step=step),
        CircleShape(
            id=f"{sid}.c",
            center=f"{sid}.O",
            radius=float(args["radius"]),
            role="secondary",
            step=step,
        ),
        *outline(sid, geometry, step),
    ]


def distance_figure(did: str, segment, v: dict, step: int, texts: Texts) -> list[Shape]:
    """Both points, the segment between them, the midpoint M and the distance."""
    ends = getattr(segment, "points", [segment, segment])  # one point twice stays a Point
    (ax, ay), (bx, by) = [(float(p.x), float(p.y)) for p in ends]
    a, b, gap = f"{did}.P1", f"{did}.P2", 0.06 * v["distance"]
    return [
        PointShape(id=a, x=ax, y=ay, label="P1", step=step),
        PointShape(id=b, x=bx, y=by, label="P2", step=step),
        SegmentShape(id=f"{did}.s", from_=a, to=b, step=step),
        PointShape(id=f"{did}.M", x=v["mid_x"], y=v["mid_y"], label="M",
                   role="secondary", step=step),
        text_at(did, "d", (v["mid_x"] + gap, v["mid_y"] - gap),
                number(v["distance"], "", texts), step),
    ]


def line_figure(lid: str, line, step: int, start: int = 1) -> list[Shape]:
    """The two given points and the endless line through them."""
    points = [
        PointShape(id=f"{lid}.P{n}", x=float(p.x), y=float(p.y), label=f"P{n}", step=step)
        for n, p in enumerate(line.points, start=start)
    ]
    through = (points[0].id, points[1].id)
    return [*points, LineShape(id=f"{lid}.l", through=through, step=step)]


def ellipse(cx: float, cy: float, rx: float, ry: float) -> list:
    """Points around a flattened circle, for the round parts of a solid."""
    turns = [2 * math.pi * i / 90 for i in range(91)]
    return [(cx + rx * math.cos(t), cy + ry * math.sin(t)) for t in turns]


def cuboid_figure(bid: str, v: dict, step: int, texts: Texts) -> list[Shape]:
    """Front face l × h; the width w goes back at 45°, drawn at half length."""
    l, w, h = v["l"], v["w"], v["h"]  # noqa: E741
    d = 0.5 * w * math.cos(math.pi / 4)
    front = [(0, 0), (l, 0), (l, h), (0, h)]
    back = [(x + d, y + d) for x, y in front]
    gap = 0.07 * max(l, w, h)
    edges = [SegmentShape(id=f"{bid}.e{n}", from_=p, to=q, step=step)
             for n, (p, q) in enumerate(zip(front, back))]
    return [
        curve(bid, "front", [*front, front[0]], step),
        curve(bid, "back", [*back, back[0]], step, role="construction"),
        *edges,
        text_at(bid, "l", (l / 2, -gap), f"l = {number(l, '', texts)}", step),
        text_at(bid, "h", (-2 * gap, h / 2), f"h = {number(h, '', texts)}", step),
        text_at(bid, "w", (l + d / 2 + gap, d / 2), f"w = {number(w, '', texts)}", step),
    ]


def cylinder_figure(bid: str, v: dict, step: int, texts: Texts) -> list[Shape]:
    """Two ellipses joined by two sides."""
    r, h = v["r"], v["h"]
    gap = 0.07 * max(2 * r, h)
    return [
        curve(bid, "bottom", ellipse(0, 0, r, 0.3 * r), step),
        curve(bid, "top", ellipse(0, h, r, 0.3 * r), step),
        SegmentShape(id=f"{bid}.left", from_=(-r, 0), to=(-r, h), step=step),
        SegmentShape(id=f"{bid}.right", from_=(r, 0), to=(r, h), step=step),
        SegmentShape(id=f"{bid}.R", from_=(0, h), to=(r, h), role="secondary", step=step),
        text_at(bid, "r", (r / 2, h + gap / 2), f"r = {number(r, '', texts)}", step),
        text_at(bid, "h", (r + gap, h / 2), f"h = {number(h, '', texts)}", step),
    ]


def cone_figure(bid: str, v: dict, step: int, texts: Texts) -> list[Shape]:
    """An ellipse for the base, two sides to the tip and the dashed height."""
    r, h = v["r"], v["h"]
    gap = 0.07 * max(2 * r, h)
    return [
        curve(bid, "bottom", ellipse(0, 0, r, 0.3 * r), step),
        SegmentShape(id=f"{bid}.left", from_=(-r, 0), to=(0, h), step=step),
        SegmentShape(id=f"{bid}.right", from_=(r, 0), to=(0, h), step=step),
        SegmentShape(id=f"{bid}.H", from_=(0, 0), to=(0, h), dashed=True, step=step),
        SegmentShape(id=f"{bid}.R", from_=(0, 0), to=(r, 0), role="secondary", step=step),
        text_at(bid, "r", (r / 2, -0.3 * r - gap), f"r = {number(r, '', texts)}", step),
        text_at(bid, "h", (gap, h / 2), f"h = {number(h, '', texts)}", step),
    ]


def moved(shape: Shape, dx: float, dy: float) -> Shape:
    """A copy of a shape, shifted. Point names like "B1.O" follow their point."""
    if shape.type == "curve":
        return shape.model_copy(update={"xs": [x + dx for x in shape.xs], "ys": [y + dy for y in shape.ys]})
    if shape.type == "segment":
        ends = {"from_": shape.from_, "to": shape.to}
        return shape.model_copy(update={k: (p[0] + dx, p[1] + dy) for k, p in ends.items() if not isinstance(p, str)})
    if shape.type in ("point", "text"):
        return shape.model_copy(update={"x": shape.x + dx, "y": shape.y + dy})
    return shape


def composite_figure(cid: str, args: dict, ws: Workspace, step: int, texts: Texts) -> list[Shape]:
    """The added solids stacked bottom to top; a cut-out one is drawn inside, from the floor."""
    shapes: list[Shape] = []
    top = 0.0
    for i, part in enumerate(args["parts"]):
        solid = ws.get(part["shape_id"])
        v = {k: float(x) for k, x in solid.items() if k not in ("kind", "volume")}
        kind, name = solid["kind"], f"{cid}.{i}"
        if kind not in SOLIDS:  # a composite used as a part has no drawing of its own
            continue
        base = top if part["op"] == "add" else 0.0
        dx = -v["l"] / 2 if kind == "cuboid" else 0.0  # the others are centred already
        dy = base + (v["r"] if kind == "sphere" else 0.0)
        shapes += [moved(s, dx, dy) for s in SOLIDS[kind](name, v, step, texts)]
        if part["op"] == "add":
            top += 2 * v["r"] if kind == "sphere" else v["h"]
    return shapes


def sphere_figure(bid: str, v: dict, step: int, texts: Texts) -> list[Shape]:
    """A circle with its equator and one radius."""
    r, o = v["r"], f"{bid}.O"
    return [
        PointShape(id=o, x=0, y=0, label=texts.get("scene.centre"), step=step),
        CircleShape(id=f"{bid}.c", center=o, radius=r, step=step),
        curve(bid, "equator", ellipse(0, 0, r, 0.3 * r), step, role="construction"),
        SegmentShape(id=f"{bid}.R", from_=o, to=(r, 0), role="secondary", step=step),
        text_at(bid, "r", (r / 2, 0.08 * r), f"r = {number(r, '', texts)}", step),
    ]


FIGURES = {"polygon_area", "shape_box", "compose_shapes", "shape_overlap", "coverage",
           "distance_midpoint", "line_through_points", "line_intersection", "point_to_line", "classify_quadrilateral", "cuboid", "cylinder", "sphere", "cone", "composite_solid"}
SOLIDS = {"cuboid": cuboid_figure, "cylinder": cylinder_figure, "sphere": sphere_figure, "cone": cone_figure}


def figure_shapes(step: Step, ws: Workspace, used: set[str], texts: Texts = ENGLISH) -> list[Shape]:
    """The drawing of one successful call. used: shapes a later call of this turn draws itself."""
    oid = step.result.ids[0]
    if oid in used:
        return []
    obj, n = ws.get(oid), step.n
    values = {k.removeprefix(f"{oid}."): v for k, v in step.result.values.items()}
    args = json.loads(step.arguments)
    if step.tool == "polygon_area":
        return polygon_figure(oid, obj, n)
    if step.tool == "shape_box":
        return box_figure(oid, obj, n, texts)
    if step.tool == "compose_shapes":
        return outline(oid, obj, n)
    if step.tool == "shape_overlap":
        inputs = [args["shape_id_1"], args["shape_id_2"]]
        dashed = [s for i in inputs
                  for s in outline(i, ws.get(i), n, role="construction", dashed=True)]
        return [*dashed, *outline(oid, obj, n)]
    if step.tool == "coverage":
        return coverage_figure(oid, obj, args, ws, n)
    if step.tool == "distance_midpoint":
        return distance_figure(oid, obj, values, n, texts)
    if step.tool == "line_through_points":
        return line_figure(oid, obj, n)
    if step.tool == "classify_quadrilateral":
        return polygon_figure(oid, obj, n, "ABCD")
    if step.tool == "point_to_line":
        given, foot = (args["px"], args["py"]), (values["foot_x"], values["foot_y"])
        shapes = [*line_figure(oid, obj, n),
                  PointShape(id=f"{oid}.P", x=given[0], y=given[1], label="P", step=n)]
        if values["distance"]:  # off the line: draw the perpendicular
            mid = ((given[0] + foot[0]) / 2, (given[1] + foot[1]) / 2)
            shapes += [
                PointShape(id=f"{oid}.F", x=foot[0], y=foot[1], label="F", role="secondary", step=n),
                SegmentShape(id=f"{oid}.d", from_=given, to=foot, dashed=True, step=n),
                text_at(oid, "dt", mid, number(values["distance"], "", texts), n),
            ]
        return shapes
    if step.tool == "line_intersection":
        second = step.result.ids[1]
        shapes = [*line_figure(oid, obj, n), *line_figure(second, ws.get(second), n, start=3)]
        if "x" in values:
            shapes.append(PointShape(id=f"{oid}.X", x=values["x"], y=values["y"], label="X", step=n))
        return shapes
    if step.tool == "composite_solid":
        return composite_figure(oid, args, ws, n, texts)
    return SOLIDS[step.tool](oid, values, n, texts)
