import type { Turn } from "../chat/types";

export const scenario1Turn: Turn = {
    language: "en",
    prompt: "Triangle with sides 5 and 7 and a 60° angle between them. Find the missing side, the angles, the area, and draw its circumcircle.",
    toolCalls: [
        { n: 1, library: "llm", display: "parse_problem(text)", result: "known: a=5, b=7, C=60° · want: c, A, B, area, circumcircle" },
        { n: 2, library: "sympy", display: "Triangle(C=(0,0), A=(7,0), B=5∠60°)", result: "Triangle created · c = √39 ≈ 6.24" },
        { n: 3, library: "sympy", display: "triangle.angles", result: "A = 43.90°, B = 76.10°, C = 60°" },
        { n: 4, library: "sympy", display: "triangle.area", result: "35√3/4 ≈ 15.16" },
        { n: 5, library: "sympy", display: "triangle.circumcircle", result: "center (3.5, 0.87), R = √13 ≈ 3.61" },
        { n: 6, library: "scene", display: "draw_scene(scene.json)", result: "4 objects rendered" },
    ],
    answer: "The missing side is **c = √39 ≈ 6.24** (law of cosines). The angles are **A ≈ 43.9°** and **B ≈ 76.1°**, and the area is **35√3/4 ≈ 15.16**. The circumcircle passes through all three corners with radius **√13 ≈ 3.61**.",
    title: "Solve a triangle + circumcircle",
    subtitle: "multi-step tool chaining",
    cards: [
        { label: "Side c", value: "6.24", note: "√39" },
        { label: "Angles", value: "43.9° · 76.1° · 60°", note: "A · B · C" },
        { label: "Area", value: "15.16", note: "35√3/4" },
        { label: "Circumradius", value: "3.61", note: "√13" },
    ],
    scene: {
        viewport: { bbox: [-1.5, 5.6, 9.5, -3.2] },
        objects: [
            { id: "C", type: "point", x: 0, y: 0, label: "C" },
            { id: "A", type: "point", x: 7, y: 0, label: "A" },
            { id: "B", type: "point", x: 2.5, y: 4.330127018922194, label: "B" },
            { id: "T1", type: "polygon", vertices: ["A", "B", "C"], role: "primary" },
            { id: "La", type: "text", x: 0.55, y: 2.35, text: "a = 5" },
            { id: "Lb", type: "text", x: 3.2, y: -0.45, text: "b = 7" },
            { id: "Lc", type: "text", x: 4.95, y: 2.55, text: "c = √39 ≈ 6.24", role: "primary" },
            { id: "K1", type: "circle", center: [3.5, 0.8660254037844386], radius: 3.605551275463989, role: "secondary", dashed: true },
            { id: "O", type: "point", x: 3.5, y: 0.8660254037844386, label: "O", role: "secondary" },
            { id: "R1", type: "segment", from: "O", to: "B", role: "secondary", dashed: true },
            { id: "LR", type: "text", x: 3.05, y: 2.75, text: "R = 3.61", role: "secondary" },
            { id: "aC", type: "angle", points: ["A", "C", "B"], label: "60°", role: "primary" },
            { id: "aA", type: "angle", points: ["B", "A", "C"], label: "43.9°", role: "secondary" },
            { id: "aB", type: "angle", points: ["C", "B", "A"], label: "76.1°", role: "highlight" },
        ],
    },
}