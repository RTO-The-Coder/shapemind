// Colour roles: the browser turns each role into a colour (tokens.css).
export type Role = "primary" | "secondary" | "result" | "construction" | "highlight" | "muted";

export type Coord = [number, number];   //[x,y]
export type PointRef = string | Coord;  // the id of a point shape, or a fixed [x, y]

// Fields every shape has.
type Base = {
    id: string;             // unique in the scene, e.g. "A", "T1"
    step?: number;          // when it appears: 1, 2, 3 … (default 1)
    role?: Role;            // colour role (default "primary"); decorations ignore it
    dashed?: boolean;       // dashed line
    label?: string;         // plain text next to the shape, e.g. "B" or "R = 3.61"
}

export type PointShape = Base & { type: "point"; x: number; y: number };
export type SegmentShape = Base & { type: "segment"; from: PointRef; to: PointRef };
export type LineShape = Base & { type: "line"; through: [PointRef, PointRef] };       // endless both ways
export type RayShape = Base & { type: "ray"; from: PointRef; through: PointRef };     // endless one way
export type PolygonShape = Base & { type: "polygon"; vertices: PointRef[] };
export type CircleShape = Base & { type: "circle"; center: PointRef; radius: number };
export type ArcShape = Base & { type: "arc"; center: PointRef; radius: number; start_deg: number; end_deg: number };
export type AngleShape = Base & { type: "angle"; points: [PointRef, PointRef, PointRef]; square?: boolean }; // arm, vertex, arm
export type CurveShape = Base & { type: "curve"; xs: number[]; ys: number[] };       // sampled points of a graph
export type TextShape = Base & { type: "text"; x: number; y: number; text: string };
export type ArrowShape = Base & { type: "arrow"; from: PointRef; to: PointRef };
export type DecorationShape = Base & { type: "decoration"; kind: string; at: Coord; size: number }; // tree, sun … or any emoji kind

export type Shape =
    | PointShape | SegmentShape | LineShape | RayShape | PolygonShape | CircleShape
    | ArcShape | AngleShape | CurveShape | TextShape | ArrowShape | DecorationShape;

export type Scene = {
    viewport?: {
        bbox: [number, number, number, number];     // [x_min, y_max, x_max, y_min]; left out = fit to the shapes
        axis?: boolean;
    };
    objects: Shape[];
};