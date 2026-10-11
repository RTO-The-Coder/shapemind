import JXG from "jsxgraph";
import { INK, ROLE_COLOURS } from './colours';
import type { PointRef, Scene, Shape } from "./types";
import { drawDecoration } from "./decorations";

export function rendererScene(board: JXG.Board, scene: Scene) {
    const byId = new Map<string, unknown>();
    // a PointRef is either the id of a shape drawn earlier, or fixed [x, y]
    const ref = (p: PointRef) => (typeof p === "string" ? byId.get(p) : p);

    for (const shape of scene.objects) {
        const element = draw(board, shape, ref);
        if (element)
            byId.set(shape.id, element);
    }
}

function draw(board: JXG.Board, shape: Shape, ref: (p: PointRef) => unknown) {
    const colour = shape.role ? ROLE_COLOURS[shape.role] : undefined;
    const stroke = colour?.stroke ?? INK;
    const dash = shape.dashed ? 2 : 0;

    switch (shape.type) {
        case "point":
            return board.create("point", [shape.x, shape.y], {
                name: shape.label ?? "", fixed: true, size: 3, color: stroke, label: { fontSize: 15 },
            });
        case "segment":
            return board.create("segment", [ref(shape.from), ref(shape.to)], {
                strokeColor: stroke, strokeWidth: 2, dash,
            });
        case "polygon":
            return board.create("polygon", shape.vertices.map(ref), {
                fillColor: colour?.fill ?? ROLE_COLOURS.primary.fill, fillOpacity: shape.role === "result" ? 0.55 : 0.25,
                borders: { strokeColor: colour?.stroke ?? ROLE_COLOURS.primary.stroke, strokeWidth: 2.5, dash },
            });
        case "text":
            return board.create("text", [shape.x, shape.y, shape.text], { fontSize: 15, color: stroke });
        case "circle":
            return board.create("circle", [ref(shape.center), shape.radius], {
                strokeColor: stroke, strokeWidth: 2, dash,
                fillColor: colour?.fill ?? "none", fillOpacity: 0.04,
            });
        case "angle":
            return board.create("angle", shape.points.map(ref), {
                type: shape.square ? "square" : "sector",
                radius: "auto",
                name: shape.label ?? "",
                strokeColor: stroke,
                fillColor: colour?.fill ?? stroke,
                fillOpacity: shape.square ? 0 : 0.15,
                label: { fontSize: 13, color: stroke },
            });
        case "line":
            return board.create("line", shape.through.map(ref), {
                strokeColor: stroke, strokeWidth: 1.5, dash,
            });
        case "ray":
            return board.create("line", [ref(shape.from), ref(shape.through)], {
                straightFirst: false, straightLast: true, strokeColor: stroke, strokeWidth: 1.5, dash,
            });
        case "curve":
            return board.create("curve", [shape.xs, shape.ys], {
                strokeColor: stroke, strokeWidth: 3, dash,
            });
        case "arrow":
            return board.create("arrow", [ref(shape.from), ref(shape.to)], {
                strokeColor: stroke, strokeWidth: 2, dash,
            });
        case "decoration":
            return drawDecoration(board, shape);
        default:
            return undefined; // the other 8 types come in 7b–7d
    }
}