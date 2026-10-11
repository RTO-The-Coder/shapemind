import type { Turn } from "../chat/types";

const h = 8.402490458516517; // 12·tan(35°), from vals.js

export const scenario3Turn: Turn = {
    language: "en",
    prompt: "A tree casts a 12 m shadow when the sun is 35° above the horizon. How tall is the tree?",
    title: "Real-world word problem",
    subtitle: "text → geometric model → answer",
    toolCalls: [
        { n: 1, library: "llm", display: "build_model(text)", result: "right triangle · adjacent = 12 m · angle = 35° · want: opposite" },
        { n: 2, library: "llm", display: "choose_relation()", result: "tan(angle) = opposite / adjacent" },
        { n: 3, library: "sympy", display: "solve(tan(35°) − h/12, h)", result: "h = 12·tan(35°) ≈ 8.40 m" },
        { n: 4, library: "sympy", display: "sqrt(12² + h²)", result: "sun ray length ≈ 14.65 m" },
        { n: 5, library: "scene", display: "draw_scene(scene.json, style='scene')", result: "tree, shadow, ray, angle" },
    ],
    answer: "The tree, its shadow and the sun ray form a **right triangle**. The shadow is the side next to the angle, and the height is the side opposite it, so **tan 35° = h / 12**. That gives **h = 12 · tan 35° ≈ 8.40 m**.",
    cards: [
        { label: "Tree height", value: "8.40 m", note: "12·tan 35°" },
        { label: "Shadow", value: "12 m", note: "given" },
        { label: "Sun angle", value: "35°", note: "given" },
        { label: "Ray length", value: "14.65 m", note: "√(12² + h²)" },
    ],
    scene: {
        viewport: { bbox: [-3, 11, 15.5, -2] },
        objects: [
            { id: "ground", type: "decoration", kind: "ground", at: [-3, 0], size: 18.5 },
            { id: "shadow", type: "polygon", vertices: [[0, 0], [12, 0], [12, 0.25], [0, 0.25]], role: "construction" },
            { id: "tree", type: "decoration", kind: "tree", at: [0, 0], size: h },
            { id: "sun", type: "decoration", kind: "sun", at: [14.2, 9.8], size: 1.4 },
            { id: "G", type: "point", x: 0, y: 0 },
            { id: "S", type: "point", x: 12, y: 0 },
            { id: "T", type: "point", x: 0, y: h, role: "primary" },
            { id: "height", type: "segment", from: "G", to: "T", role: "primary" },
            { id: "ray", type: "segment", from: "T", to: "S", role: "primary", dashed: true },
            { id: "a35", type: "angle", points: ["T", "S", "G"], label: "35°", role: "primary" },
            { id: "a90", type: "angle", points: ["S", "G", "T"], square: true },
            { id: "Lshadow", type: "text", x: 5.2, y: -0.8, text: "shadow = 12 m" },
            { id: "Lh", type: "text", x: -2.9, y: h / 2 - 1.2, text: "h ≈ 8.40 m", role: "primary" },
            { id: "Lray", type: "text", x: 6.8, y: 5.3, text: "sun ray ≈ 14.65 m", role: "primary" },
        ],
    },
};