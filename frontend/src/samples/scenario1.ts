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
}