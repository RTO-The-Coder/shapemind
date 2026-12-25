import time
from typing import Literal, TypedDict

from pydantic_ai import Agent, ModelRetry, RunContext, capture_run_messages
from pydantic_ai.exceptions import (
    ModelAPIError,
    UnexpectedModelBehavior,
    UsageLimitExceeded,
)
from pydantic_ai.messages import (
    ModelMessage,
    ModelRequest,
    ModelResponse,
    RetryPromptPart,
    SystemPromptPart,
    ToolCallPart,
    ToolReturnPart,
)
from pydantic_ai.models.openai import OpenAIChatModel
from pydantic_ai.providers.openai import OpenAIProvider
from pydantic_ai.usage import UsageLimits

from shapemind.agent.context import build_context
from shapemind.agent.conversation import Conversation
from shapemind.agent.language import in_language
from shapemind.agent.models import AgentRun, Step, REJECTED
from shapemind.agent.prompts import system_prompt
from shapemind.agent.router import groups_of, only, route, tools_for
from shapemind.tools import circles, coordinates, geometry, shapes, solids
from shapemind.tools.result import ToolResult
from shapemind.tools.workspace import Workspace

BASE_URL = "http://localhost:1234/v1"  # LM Studio
MODEL = "qwen/qwen3.5-9b"
MAX_TURNS = 10  # safety limit: LLM calls per question

model = OpenAIChatModel(
    MODEL, provider=OpenAIProvider(base_url=BASE_URL, api_key="no-key")
)  # LM Studio ignores the key
agent = Agent(model=model, deps_type=Conversation, retries=MAX_TURNS)


@agent.tool
def triangle_from_sas(
    ctx: RunContext[Workspace], a: float, angle_c_deg: float, b: float
) -> ToolResult:
    """Build a triangle from two sides a, b and the angle C between them.
    Returns sides, angles, area and the triangle id.

    Args:
        a: First side length
        angle_c_deg: Angle between a and b, in degrees
        b: Second side length
    """
    return geometry.triangle_from_sas(
        ctx.deps.workspace, a=a, angle_c_deg=angle_c_deg, b=b
    )


@agent.tool
def triangle_from_sss(
    ctx: RunContext[Workspace], a: float, b: float, c: float
) -> ToolResult:
    """Build a triangle when all three sides are known.
    Returns angles A, B, C, area and the triangle id.

    Args:
        a: First side length
        b: Second side length
        c: Third side length
    """
    return geometry.triangle_from_sss(ctx.deps.workspace, a=a, b=b, c=c)


@agent.tool
def triangle_from_asa(
    ctx: RunContext[Workspace], angle_a_deg: float, c: float, angle_b_deg: float
) -> ToolResult:
    """Build a triangle from two angles A, B and the side c between them.
    Returns the sides a, b, the angle C, the area and the triangle id.
    Each side is named after the corner OPPOSITE it: from the first angle's corner A
    the distance to the third corner is b (not a); from corner B it is a.

    Args:
        angle_a_deg: First angle, at one end of side c, in degrees
        c: Length of the side between the two angles
        angle_b_deg: Second angle, at the other end of side c, in degrees
    """
    return geometry.triangle_from_asa(
        ctx.deps.workspace, angle_a_deg=angle_a_deg, c=c, angle_b_deg=angle_b_deg
    )


@agent.tool
def triangle_from_aas(
    ctx: RunContext[Workspace], angle_a_deg: float, angle_b_deg: float, a: float
) -> ToolResult:
    """Build a triangle from two angles A, B and a side that is NOT between them:
    the side a, opposite angle A.

    Args:
        angle_a_deg: The angle opposite the known side, in degrees
        angle_b_deg: The other given angle, in degrees
        a: Length of the known side, opposite the first angle
    """
    return geometry.triangle_from_aas(
        ctx.deps.workspace, angle_a_deg=angle_a_deg, angle_b_deg=angle_b_deg, a=a
    )


@agent.tool
def triangle_from_ssa(
    ctx: RunContext[Workspace], a: float, b: float, angle_a_deg: float
) -> ToolResult:
    """Build a triangle from two sides a, b and an angle A that is NOT between them
    (angle A is opposite side a). There can be 0, 1 or 2 triangles.
    Returns solution_count and the values of each triangle by id, e.g. T1.c and T2.c.

    Args:
        a: Side opposite angle A
        b: The other known side
        angle_a_deg: Angle A in degrees, opposite side a
    """
    return geometry.triangle_from_ssa(
        ctx.deps.workspace, a=a, b=b, angle_a_deg=angle_a_deg
    )


@agent.tool
def circumcircle(ctx: RunContext[Workspace], triangle_id: str) -> ToolResult:
    """The circle through all three corners of a triangle built earlier.
    Returns radius R and centre.

    Args:
        triangle_id: Id of a triangle, e.g. T1
    """
    return geometry.circumcircle(ctx.deps.workspace, triangle_id=triangle_id)


@agent.tool
def circle_measure(
    ctx: RunContext[Workspace],
    radius: float | None = None,
    diameter: float | None = None,
) -> ToolResult:
    """Circumference and area of a whole circle, from its radius or its diameter.
    Give exactly one of the two, the one named in the question. Do not convert it.
    Only for a circle whose radius or diameter is given in the question. Not for a
    triangle's circumcircle: circumcircle already returns that circle's radius and centre.

    Args:
        radius: Radius of the circle
        diameter: Diameter of the circle
    """
    return circles.circle_measure(ctx.deps.workspace, radius=radius, diameter=diameter)


@agent.tool
def circle_sector(
    ctx: RunContext[Workspace], radius: float, angle_deg: float
) -> ToolResult:
    """Arc length and area of a sector (a slice of a circle, like a pizza slice),
    from the circle's radius and the angle at its centre.

    Args:
        radius: Radius of the circle
        angle_deg: Centre angle of the sector in degrees, as given in the question
    """
    return circles.circle_sector(ctx.deps.workspace, radius=radius, angle_deg=angle_deg)


@agent.tool
def circle_chord(
    ctx: RunContext[Workspace],
    radius: float,
    distance_from_centre: float | None = None,
    central_angle_deg: float | None = None,
) -> ToolResult:
    """Length of a chord (a straight line joining two points of a circle).
    Give exactly one of: the chord's distance from the centre, or the centre
    angle it spans. Do not calculate the other one yourself.

    Args:
        radius: Radius of the circle
        distance_from_centre: Shortest distance from the centre to the chord
        central_angle_deg: Angle at the centre spanned by the chord, in degrees
    """
    return circles.circle_chord(
        ctx.deps.workspace,
        radius=radius,
        distance_from_centre=distance_from_centre,
        central_angle_deg=central_angle_deg,
    )


@agent.tool
def circle_tangent_from_point(
    ctx: RunContext[Workspace], radius: float, distance: float
) -> ToolResult:
    """The tangent from a point outside a circle: the length to the touch point,
    and the angle of the circle that is visible from the point.

    Args:
        radius: Radius of the circle
        distance: Distance from the point to the circle's CENTRE
    """
    return circles.circle_tangent_from_point(
        ctx.deps.workspace, radius=radius, distance=distance
    )


@agent.tool
def circle_through_points(
    ctx: RunContext[Workspace], x1: float, y1: float, x2: float, y2: float, x3: float, y3: float
) -> ToolResult:
    """The circle through three points: the spot equally far from all three
    (its centre) and that distance (its radius).

    Args:
        x1: x of the first point
        y1: y of the first point
        x2: x of the second point
        y2: y of the second point
        x3: x of the third point
        y3: y of the third point
    """
    return circles.circle_through_points(ctx.deps.workspace, x1, y1, x2, y2, x3, y3)


@agent.tool
def polygon_area(ctx: RunContext[Workspace], points: list[list[float]]) -> ToolResult:
    """Exact area and perimeter of a polygon (triangle, rectangle, any straight-sided
    shape) from its corners. List the corners in order around the shape, as
    [x, y] pairs, e.g. [[0, 0], [4, 0], [4, 3]]. Copy the numbers from the question.

    Args:
        points: Corners of the polygon as [x, y] pairs, in order around the shape
    """
    return shapes.polygon_area(ctx.deps.workspace, points=points)


@agent.tool
def shape_box(
    ctx: RunContext[Workspace], width: float, height: float, x: float | None = None, y: float | None = None
) -> ToolResult:
    """A rectangle from its width and height, such as a wall, a door or a floor.
    Only when width and height are given; for corner points use polygon_area.
    Returns its area. Use this when sizes are given; when corner points are given,
    use polygon_area instead.

    Args:
        width: Horizontal size of the rectangle
        height: Vertical size of the rectangle
        x: Left edge. When combining several shapes, set it so separate parts do not overlap
        y: Bottom edge. Same rule as x
    """
    return shapes.shape_box(ctx.deps.workspace, width=width, height=height, x=x, y=y)


class Part(TypedDict):
    shape_id: str
    op: Literal["add", "subtract"]


@agent.tool
def compose_shapes(ctx: RunContext[Workspace], parts: list[Part]) -> ToolResult:
    """Area of a shape made of other shapes, such as a wall minus its windows.
    First make every part with shape_box or polygon_area, one call for each part,
    even if two are the same size. Parts must not overlap each other. Then call
    this with their ids.

    Args:
        parts: Each shape id with "add" or "subtract", e.g. [{"shape_id": "S1", "op": "add"}]
    """
    return shapes.compose_shapes(ctx.deps.workspace, parts=parts)


@agent.tool
def shape_overlap(
    ctx: RunContext[Workspace], shape_id_1: str, shape_id_2: str
) -> ToolResult:
    """The area that two shapes share. Build both shapes first (shape_box or
    polygon_area), then pass their ids.

    Args:
        shape_id_1: Id of the first shape, e.g. "S1"
        shape_id_2: Id of the second shape, e.g. "S2"
    """
    return shapes.shape_overlap(ctx.deps.workspace, shape_id_1, shape_id_2)


@agent.tool
def coverage(
    ctx: RunContext[Workspace], area_id: str, radius: float,
    center_x: float | None = None, center_y: float | None = None,
) -> ToolResult:
    """How much of a shape is NOT reached by a circle (Wi-Fi router, sprinkler).
    Build the shape first, then pass its id.

    Args:
        area_id: Id of the shape, e.g. "S1"
        radius: How far the router or sprinkler reaches
        center_x: x of its position; leave out if it is in the middle of the shape
        center_y: y of its position; leave out if it is in the middle of the shape
    """
    return shapes.coverage(ctx.deps.workspace, area_id, radius, center_x, center_y)


@agent.tool
def count_pieces(
    ctx: RunContext[Workspace], piece_width: float, piece_height: float,
    area_id: str | None = None, area_value: float | None = None, spare_pct: float = 0,
    area_unit: Literal["mm", "cm", "m"] = "m", piece_unit: Literal["mm", "cm", "m"] = "m",
) -> ToolResult:
    """Estimate how many tiles, boards or other pieces cover an area.
    Never calculate the area yourself or convert units. Say it is an estimate.

    Args:
        piece_width: Width of one piece, as the user gave it
        piece_height: Height of one piece, as the user gave it
        area_id: Id of a shape built earlier, e.g. "S1"
        area_value: The area, only if the user gave it as one number
        spare_pct: Extra percentage for waste, e.g. 10
        area_unit: Unit of the shape or area
        piece_unit: Unit of the piece sizes
    """
    return shapes.count_pieces(
        ctx.deps.workspace, piece_width, piece_height, area_id, area_value,
        spare_pct, area_unit, piece_unit,
    )


@agent.tool
def distance_midpoint(
    ctx: RunContext[Workspace], x1: float, y1: float, x2: float, y2: float
) -> ToolResult:
    """Distance between two points and the midpoint between them.

    Args:
        x1: x of the first point
        y1: y of the first point
        x2: x of the second point
        y2: y of the second point
    """
    return coordinates.distance_midpoint(ctx.deps.workspace, x1, y1, x2, y2)


@agent.tool
def line_through_points(
    ctx: RunContext[Workspace], x1: float, y1: float, x2: float, y2: float
) -> ToolResult:
    """The straight line through two points: its equation, slope, y-intercept
    and angle to the x-axis.

    Args:
        x1: x of the first point
        y1: y of the first point
        x2: x of the second point
        y2: y of the second point
    """
    return coordinates.line_through_points(ctx.deps.workspace, x1, y1, x2, y2)


@agent.tool
def line_intersection(
    ctx: RunContext[Workspace],
    x1: float, y1: float, x2: float, y2: float,
    x3: float, y3: float, x4: float, y4: float,
) -> ToolResult:
    """Where two straight lines cross and the angle between them, or that they
    are parallel or the same line. Each line is given by two points on it.

    Args:
        x1: x of the first point on line 1
        y1: y of the first point on line 1
        x2: x of the second point on line 1
        y2: y of the second point on line 1
        x3: x of the first point on line 2
        y3: y of the first point on line 2
        x4: x of the second point on line 2
        y4: y of the second point on line 2
    """
    return coordinates.line_intersection(
        ctx.deps.workspace, x1, y1, x2, y2, x3, y3, x4, y4
    )


@agent.tool
def point_to_line(
    ctx: RunContext[Workspace], px: float, py: float, x1: float, y1: float, x2: float, y2: float
) -> ToolResult:
    """Shortest (perpendicular) distance from a point to the straight line
    through two other points, and the closest point on that line.

    Args:
        px: x of the point to measure from
        py: y of the point to measure from
        x1: x of the first point on the line
        y1: y of the first point on the line
        x2: x of the second point on the line
        y2: y of the second point on the line
    """
    return coordinates.point_to_line(ctx.deps.workspace, px, py, x1, y1, x2, y2)


@agent.tool
def classify_quadrilateral(
    ctx: RunContext[Workspace], points: list[list[float]]
) -> ToolResult:
    """What kind of four-sided shape these 4 corners make (square, rectangle,
    rhombus, parallelogram, trapezoid, kite or general), with sides, angles and diagonals.
    Use this to check whether four corners are really a rectangle or square.

    Args:
        points: the 4 corners as [x, y], in order around the shape
    """
    return shapes.classify_quadrilateral(ctx.deps.workspace, points)


@agent.tool
def cuboid(
    ctx: RunContext[Workspace], l: float, w: float, h: float  # noqa: E741
) -> ToolResult:
    """A 3D box (room, tank, brick): volume, surface area and diagonals.

    Args:
        l: Length
        w: Width
        h: Height
    """
    return solids.cuboid(ctx.deps.workspace, l=l, w=w, h=h)


@agent.tool
def cylinder(ctx: RunContext[Workspace], r: float, h: float) -> ToolResult:
    """Volume and total surface area of a cylinder (can, pipe, round tank).

    Args:
        r: Radius (half the diameter)
        h: Height
    """
    return solids.cylinder(ctx.deps.workspace, r=r, h=h)


@agent.tool
def sphere(ctx: RunContext[Workspace], r: float) -> ToolResult:
    """Volume and surface area of a sphere (ball, globe).

    Args:
        r: Radius (half the diameter)
    """
    return solids.sphere(ctx.deps.workspace, r=r)


@agent.tool
def cone(ctx: RunContext[Workspace], r: float, h: float) -> ToolResult:
    """Volume, slant height and surfaces of a cone (ice-cream cone, cone roof, funnel).
    "lateral" is the side only, such as the wafer or the roof; "surface" includes the base.

    Args:
        r: Base radius (half the diameter)
        h: Height, straight up from the base to the tip
    """
    return solids.cone(ctx.deps.workspace, r=r, h=h)


@agent.tool
def composite_solid(ctx: RunContext[Workspace], parts: list[Part]) -> ToolResult:
    """Volume of a solid made of other solids, such as a silo (cylinder plus cone roof)
    or a block with a hole. First make every part with cuboid, cylinder, cone or
    sphere, one call for each part. Then call this with their ids.

    Args:
        parts: Each solid id with "add" or "subtract", e.g. [{"shape_id": "B1", "op": "add"}]
    """
    return solids.composite_solid(ctx.deps.workspace, parts=parts)


def steps_from(messages: list[ModelMessage]) -> list[Step]:
    """One Step per tool call: what the model asked for, paired with what our tool returned."""
    calls: dict[str, ToolCallPart] = {}  # tool_call_id → the model's request
    steps: list[Step] = []

    for message in messages:
        for part in message.parts:
            if isinstance(part, ToolCallPart):  # the model asks for a tool
                calls[part.tool_call_id] = part
                continue

            if isinstance(part, ToolReturnPart):  # our tool's answer, same id
                result = part.content
            elif isinstance(part, RetryPromptPart) and part.tool_call_id in calls:
                # Pydantic AI refused the call (unknown tool, bad arguments)
                result = ToolResult(
                    ok=False, summary=REJECTED, error=part.model_response()
                )
            else:
                continue  # thinking, text, prompts: not a step

            call = calls[part.tool_call_id]
            steps.append(
                Step(
                    n=len(steps) + 1,
                    tool=call.tool_name,
                    arguments=call.args_as_json_str(),
                    result=result,
                )
            )
    return steps


async def run(question: str, conversation: Conversation | None = None) -> AgentRun:
    if conversation is None:
        conversation = Conversation()

    started = time.perf_counter()
    if not conversation.messages:
        rules = SystemPromptPart(system_prompt(conversation.language))
        conversation.messages = [ModelRequest(parts=[rules])]
    history = build_context(
        conversation=conversation
    )  # what Qwen sees; the stored chat stays complete
    earlier = len(history)

    agent_run = AgentRun(
        question=question, model=MODEL, answer="Stopped: too many steps."
    )

    try:  # before the capture below: it only records the first run inside it
        names = tools_for(set(await route(question, model)) | conversation.groups)
    except (ModelAPIError, UnexpectedModelBehavior):
        names = set()  # router failed: offer all tools

    with capture_run_messages() as messages:  # kept even when the run is cut off
        try:
            result = await agent.run(
                question,
                message_history=history,  # whole chat up to follow-up 6, then the window
                deps=conversation,
                model_settings={"temperature": 0},
                usage_limits=UsageLimits(request_limit=MAX_TURNS),
                capabilities=[only(names)],
            )
            agent_run.status = "answered"
            agent_run.answer = result.output
            agent_run.language_ok = in_language(result.output, conversation.language)
            conversation.messages = [*conversation.messages, *result.new_messages()]
        except (UsageLimitExceeded, UnexpectedModelBehavior):
            pass  # a limit was hit: status stays "stopped"
        except ModelAPIError as e:
            agent_run.status = "error"
            agent_run.answer = f"Could not get a reply from the model: {e}"

    agent_run.steps = steps_from(messages=messages[earlier:])
    conversation.groups |= groups_of([step.tool for step in agent_run.steps])
    agent_run.duration_ms = round((time.perf_counter() - started) * 1000)
    responses = [m for m in messages[earlier:] if isinstance(m, ModelResponse)]
    inputs = [r.usage.input_tokens for r in responses]
    agent_run.tokens_in = sum(inputs)
    agent_run.max_tokens_in = max(inputs, default=0)
    return agent_run


LANGUAGE_NAMES = {"en": "English", "de": "German", "fr": "French"}


@agent.output_validator
def answer_in_language(ctx: RunContext[Conversation], answer: str) -> str:
    """Qwen's first answer in the wrong language goes back once; the rewrite is kept either way."""
    if ctx.retry == 0 and not in_language(answer, ctx.deps.language):
        name = LANGUAGE_NAMES[ctx.deps.language]
        raise ModelRetry(
            f"Your answer was not in {name}. Write the same answer again in {name}."
        )
    return answer
