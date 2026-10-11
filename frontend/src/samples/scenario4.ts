import type { Turn } from "../chat/types";

export const scenario4Turn: Turn = {
    language: "en",
    prompt: "Plot A is the rectangle (0,0)–(8,5). Plot B is the triangle (4,2), (12,2), (6,9). Shade where they overlap and give the overlapping area.",
    title: "Area of overlapping shapes",
    subtitle: "polygon operations",
    toolCalls: [
        { n: 1, library: "llm", display: "parse_shapes(text)", result: "rectangle A, triangle B" },
        { n: 2, library: "shapely", display: "box(0,0,8,5) · Polygon(B)", result: "area A = 40, area B = 28" },
        { n: 3, library: "shapely", display: "A.intersection(B)", result: "4-corner polygon, area = 10.71" },
        { n: 4, library: "shapely", display: "A.union(B).area", result: "57.29" },
        { n: 5, library: "scene", display: "draw_scene(scene.json)", result: "2 shapes + shaded overlap" },
    ],
    answer: "The two plots overlap in a four-sided region with corners (4,2), (8,2), (8,5) and (4.86,5). Its area is **≈ 10.71** (exactly **75/7**). Together the two plots cover **57.29**.",
    cards: [
        { label: "Rectangle A", value: "40.00", note: "8 × 5" },
        { label: "Triangle B", value: "28.00", note: "½ · 8 · 7" },
        { label: "Overlap", value: "10.71", note: "75/7" },
        { label: "Union", value: "57.29", note: "40 + 28 − 10.71" },
    ],
    scene: {
        viewport: { bbox: [-1.2, 10, 13.5, -1.2], axis: true },
        objects: [
            { id: "A", type: "polygon", vertices: [[0, 0], [8, 0], [8, 5], [0, 5]], role: "secondary" },
            { id: "B", type: "polygon", vertices: [[4, 2], [12, 2], [6, 9]], role: "highlight" },
            { id: "P1", type: "point", x: 8, y: 5, role: "result" },
            { id: "P2", type: "point", x: 8, y: 2, role: "result" },
            { id: "P3", type: "point", x: 4, y: 2, role: "result" },
            { id: "P4", type: "point", x: 4.857142857142857, y: 5, role: "result" },
            { id: "overlap", type: "polygon", vertices: ["P1", "P2", "P3", "P4"], role: "result" },
            { id: "LA", type: "text", x: 1, y: 4.2, text: "A · 40", role: "secondary" },
            { id: "LB", type: "text", x: 8.6, y: 4, text: "B · 28", role: "highlight" },
            { id: "Lo", type: "text", x: 5.55, y: 3.4, text: "10.71" },
        ],
    },
};