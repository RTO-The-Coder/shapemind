import type { Turn } from "../chat/types";

export const scenario5Turn: Turn = {
    language: "en",
    prompt: "Triangle with a = 7, b = 10 and angle A = 40°. Solve it.",
    title: "Ambiguous case: the agent finds two triangles",
    subtitle: "agent reasoning + verification",
    toolCalls: [
        { n: 1, library: "llm", display: "parse_problem(text)", result: "SSA case (two sides + non-included angle) → check for ambiguity" },
        { n: 2, library: "sympy", display: "solve(sin(B) − 10·sin(40°)/7, B)", result: "B = 66.67° or B = 113.33°" },
        { n: 3, library: "llm", display: "verify(A + B < 180°)", result: "both valid → 2 triangles" },
        { n: 4, library: "sympy", display: "Triangle(...) × 2", result: "c = 10.43 / c = 4.89" },
        { n: 5, library: "sympy", display: "Circle(C, r=7) ∩ Ray(A, 40°)", result: "2 intersection points: B₁, B₂" },
        { n: 6, library: "scene", display: "draw_scene(scene.json)", result: "both triangles + construction circle" },
    ],
    answer: "This data fits **two different triangles**. The side a = 7 can swing to meet the 40° line in two places, which the dashed circle shows. **Triangle 1:** B ≈ 66.7°, C ≈ 73.3°, c ≈ 10.43. **Triangle 2:** B ≈ 113.3°, C ≈ 26.7°, c ≈ 4.89.",
    cards: [
        { label: "Solutions", value: "2", note: "SSA ambiguous case" },
        { label: "Triangle 1", value: "B 66.7° · c 10.43", note: "area 33.53" },
        { label: "Triangle 2", value: "B 113.3° · c 4.89", note: "area 15.71" },
    ],
    scene: {
        viewport: { bbox: [-1.5, 8.6, 12.8, -2.2] },
        objects: [
            { id: "A", type: "point", x: 0, y: 0, label: "A" },
            { id: "C", type: "point", x: 10, y: 0, label: "C" },
            { id: "B1", type: "point", x: 7.9915, y: 6.7057, label: "B₁", role: "secondary" },
            { id: "B2", type: "point", x: 3.7450, y: 3.1424, label: "B₂", role: "primary" },
            { id: "ray", type: "ray", from: "A", through: [0.766044443, 0.6427876097], role: "construction", dashed: true },
            { id: "circle", type: "circle", center: "C", radius: 7, role: "construction", dashed: true },
            { id: "T1", type: "polygon", vertices: ["A", "B1", "C"], role: "secondary" },
            { id: "T2", type: "polygon", vertices: ["A", "B2", "C"], role: "primary" },
            { id: "angA", type: "angle", points: ["C", "A", "B1"], label: "40°" },
            { id: "Lb", type: "text", x: 4.6, y: -0.6, text: "b = 10" },
            { id: "La1", type: "text", x: 9.5, y: 4.2, text: "a = 7", role: "secondary" },
            { id: "La2", type: "text", x: 7.1, y: 2.25, text: "a = 7", role: "primary" },
            { id: "note", type: "text", x: 7.6, y: -1.7, text: "dashed circle: all points 7 away from C", role: "construction" },
        ],
    },
};