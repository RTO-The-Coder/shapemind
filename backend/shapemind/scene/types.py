from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field

# Colour roles: the browser turns each role into a colour (tokens.css)
Role = Literal["primary", "secondary", "result", "construction", "highlight", "muted"]

Coord = tuple[float, float]  # [x, y] in the JSON
PointRef = str | Coord  # the id of a point shape, or a fixed [x, y]


class Base(BaseModel):
    """Fields every shape has."""

    # from_ in Python, "from" in the JSON (from is a Python keyword)
    model_config = ConfigDict(validate_by_name=True, serialize_by_alias=True)

    id: str  # unique in the scene, e.g. "A", "T1"
    step: int = 1  # when it appears: 1, 2, 3 …
    role: Role = "primary"  # colour role; decorations ignore it
    dashed: bool = False
    label: str = ""  # plain text next to the shape, e.g. "B" or "R = 3.61"


class PointShape(Base):
    type: Literal["point"] = "point"
    x: float
    y: float


class SegmentShape(Base):
    type: Literal["segment"] = "segment"
    from_: PointRef = Field(alias="from")
    to: PointRef


class LineShape(Base):
    type: Literal["line"] = "line"  # endless both ways
    through: tuple[PointRef, PointRef]


class RayShape(Base):
    type: Literal["ray"] = "ray"  # endless one way
    from_: PointRef = Field(alias="from")
    through: PointRef


class PolygonShape(Base):
    type: Literal["polygon"] = "polygon"
    vertices: list[PointRef]


class CircleShape(Base):
    type: Literal["circle"] = "circle"
    center: PointRef
    radius: float


class ArcShape(Base):
    type: Literal["arc"] = "arc"
    center: PointRef
    radius: float
    start_deg: float
    end_deg: float


class AngleShape(Base):
    type: Literal["angle"] = "angle"
    points: tuple[PointRef, PointRef, PointRef]  # arm, vertex, arm
    square: bool = False  # right-angle mark


class CurveShape(Base):
    type: Literal["curve"] = "curve"  # sampled points of a graph
    xs: list[float]
    ys: list[float]


class TextShape(Base):
    type: Literal["text"] = "text"
    x: float
    y: float
    text: str


class ArrowShape(Base):
    type: Literal["arrow"] = "arrow"
    from_: PointRef = Field(alias="from")
    to: PointRef


class DecorationShape(Base):
    type: Literal["decoration"] = "decoration"  # tree, sun … or any emoji kind
    kind: str
    at: Coord
    size: float


# "type" tells Pydantic (and later TypeScript) which shape a JSON object is
Shape = Annotated[
    PointShape
    | SegmentShape
    | LineShape
    | RayShape
    | PolygonShape
    | CircleShape
    | ArcShape
    | AngleShape
    | CurveShape
    | TextShape
    | ArrowShape
    | DecorationShape,
    Field(discriminator="type"),
]


class Viewport(BaseModel):
    bbox: tuple[float, float, float, float]  # [x_min, y_max, x_max, y_min]
    axis: bool = False


class Scene(BaseModel):
    viewport: Viewport
    objects: list[Shape] = []
