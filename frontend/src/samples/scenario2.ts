import type { Turn } from "../chat/types";

// 200 x-values from 0 to 2π, and both functions at each x (NumPy does this in Phase 2)
const N = 200;
const xs = Array.from({ length: N }, (_, i) => (2 * Math.PI * i) / (N - 1));
const sinYs = xs.map((x) => Math.sin(x));
const gYs = xs.map((x) => 2 * Math.sin(x - Math.PI / 4));
const PI = Math.PI;

export const scenario2Turn: Turn = {
    language: "en",
    prompt: "Plot sin(x) and 2·sin(x − π/4) from 0 to 2π and explain what changed.",
    title: "Compare two trig functions",
    subtitle: "function sampling + annotation",
    toolCalls: [
        { n: 1, library: "llm", display: "parse_functions(text)", result: "f(x)=sin(x), g(x)=2·sin(x−π/4), x∈[0, 2π]" },
        { n: 2, library: "numpy", display: "np.linspace(0, 2π, 200)", result: "200 x-values" },
        { n: 3, library: "numpy", display: "np.sin(x) · 2*np.sin(x−π/4)", result: "2 × 200 y-values" },
        { n: 4, library: "sympy", display: "analyze(g)", result: "amplitude 2 · phase shift +π/4 · period 2π" },
        { n: 5, library: "scene", display: "draw_scene(scene.json)", result: "2 curves + 2 annotations" },
    ],
    answer: "Two things changed. The factor **2** stretches the wave vertically, so it now reaches **±2** instead of ±1. The **−π/4** inside the bracket moves the whole wave **π/4 to the right**. The period stays **2π**.",
    cards: [
        { label: "Amplitude", value: "1 → 2", note: "×2 stretch" },
        { label: "Phase shift", value: "+π/4", note: "≈ 0.785 right" },
        { label: "Period", value: "2π", note: "unchanged" },
        { label: "Samples", value: "200", note: "np.linspace" },
    ],
    scene: {
        viewport: { bbox: [-0.5, 2.7, 6.9, -2.7], axis: true },
        objects: [
            { id: "guideTop", type: "segment", from: [0, 2], to: [6.6, 2], role: "muted", dashed: true },
            { id: "guideBottom", type: "segment", from: [0, -2], to: [6.6, -2], role: "muted", dashed: true },
            { id: "f", type: "curve", xs, ys: sinYs, role: "construction" },
            { id: "g", type: "curve", xs, ys: gYs, role: "highlight" },
            { id: "Lf", type: "text", x: 0.12, y: 0.62, text: "sin(x)", role: "construction" },
            { id: "Lg", type: "text", x: 2.55, y: 2.25, text: "2·sin(x − π/4)", role: "highlight" },
            { id: "shift", type: "arrow", from: [PI / 2, 1], to: [(3 * PI) / 4, 1], role: "primary" },
            { id: "Lshift", type: "text", x: 1.62, y: 0.78, text: "shift π/4", role: "primary" },
            { id: "amp", type: "arrow", from: [(3 * PI) / 4 + 0.08, 0], to: [(3 * PI) / 4 + 0.08, 2], role: "secondary", dashed: true },
            { id: "Lamp", type: "text", x: 2.48, y: 1.0, text: "amplitude 2", role: "secondary" },
            { id: "pi1", type: "text", x: PI / 2 - 0.1, y: -2.35, text: "π/2", role: "construction" },
            { id: "pi2", type: "text", x: PI - 0.1, y: -2.35, text: "π", role: "construction" },
            { id: "pi3", type: "text", x: (3 * PI) / 2 - 0.1, y: -2.35, text: "3π/2", role: "construction" },
            { id: "pi4", type: "text", x: 2 * PI - 0.1, y: -2.35, text: "2π", role: "construction" },
        ],
    },
};