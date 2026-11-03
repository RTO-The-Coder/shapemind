import type { Role } from "./types";

export const INK = "#1d2330";   // points and labels without a role

export const ROLE_COLOURS: Record<Role, { stroke: string; fill: string }> = {
    primary: { stroke: "#c2620f", fill: "#ffb35c" },
    secondary: { stroke: "#2f6fde", fill: "#2f6fde" },
    result: { stroke: "#8a2fb8", fill: "#b45ce0" },
    construction: { stroke: "#94a3b8", fill: "#94a3b8" },
    highlight: { stroke: "#0f9d8a", fill: "#0f9d8a" },
    muted: { stroke: "#cbd5e1", fill: "#cbd5e1" },
}