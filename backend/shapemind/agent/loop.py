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
from shapemind.tools import circles, geometry, shapes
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
    ctx: RunContext[Workspace], width: float, height: float, x: float = 0, y: float = 0
) -> ToolResult:
    """A rectangle from its width and height, such as a wall, a door or a floor.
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
