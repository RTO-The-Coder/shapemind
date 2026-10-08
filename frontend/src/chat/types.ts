import type { Language } from "../i18n";

export type Library = "sympy" | "numpy" | "shapely" | "scene" | "llm";

export type ToolCall = {
    n: number;
    library: Library;
    display: string;
    result: string;
}

export type Turn = {
    language: Language;
    prompt: string;
    toolCalls: ToolCall[];
    answer: string;
    title: string;
    subtitle: string;
}