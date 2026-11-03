import JXG from "jsxgraph";
import type { DecorationShape } from "./types";

type Recipe = (board: JXG.Board, d: DecorationShape) => void;

// kind = a recipe name below, or any emoji (e.g. "🚲"), which is drawn as a picture
const RECIPES: Record<string, Recipe> = { tree: drawTree, sun: drawSun, ground: drawGround };

export function drawDecoration(board: JXG.Board, d: DecorationShape) {
    const recipe = RECIPES[d.kind] ?? drawEmoji;
    recipe(board, d);
    return undefined; // scenery: no other shape refers to it
}

// at = foot of the trunk; size = tree height. Proportions from the mockup's 8.4 m tree.
function drawTree(board: JXG.Board, { at: [x, y], size }: DecorationShape) {
    const k = size / 8.4;
    const top = y + size - 1.5 * k;
    board.create("polygon", [[x - 0.25 * k, y], [x + 0.25 * k, y], [x + 0.25 * k, top], [x - 0.25 * k, top]], {
        fillColor: "#8b5a2b", fillOpacity: 1, borders: { visible: false }, vertices: { visible: false }, fixed: true,
    });
    for (const [dx, dy, r] of [[0, -0.6, 1.7], [-1.1, -1.6, 1.3], [1.1, -1.6, 1.3]]) {
        board.create("circle", [[x + dx * k, y + size + dy * k], r * k], {
            fillColor: "#4f9a50", fillOpacity: 0.95, strokeColor: "#3d7d3e", fixed: true,
        });
    }
}

// at = centre; size = diameter
function drawSun(board: JXG.Board, { at, size }: DecorationShape) {
    board.create("circle", [at, size / 2], { fillColor: "#f2b01e", fillOpacity: 1, strokeColor: "#e0a000", fixed: true });
}

// at = left end of the ground line; size = length
function drawGround(board: JXG.Board, { at: [x, y], size }: DecorationShape) {
    const depth = size * 0.1;
    board.create("polygon", [[x, y], [x + size, y], [x + size, y - depth], [x, y - depth]], {
        fillColor: "#d9ead3", fillOpacity: 1, borders: { strokeColor: "#a7c79a" }, vertices: { visible: false }, fixed: true,
    });
}

// at = bottom middle; size = height. The emoji is painted once into a small picture,
// which JSXGraph places in drawing units, so it grows and shrinks with zoom.
function drawEmoji(board: JXG.Board, { kind, at: [x, y], size }: DecorationShape) {
    board.create("image", [emojiPicture(kind), [x - size / 2, y], [size, size]], { fixed: true });
}

function emojiPicture(emoji: string): string {
    const canvas = document.createElement("canvas");
    canvas.width = canvas.height = 128;
    const g = canvas.getContext("2d")!;
    g.font = "110px serif";
    g.textAlign = "center";
    g.textBaseline = "middle";
    g.fillText(emoji, 64, 70);
    return canvas.toDataURL(); // the picture as a text URL ("data:image/png;base64,…")
}