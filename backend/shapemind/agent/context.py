from pydantic_ai.messages import (
    ModelMessage,
    ModelRequest,
    SystemPromptPart,
    ToolCallPart,
    ToolReturnPart,
    UserPromptPart,
)

from shapemind.agent.conversation import Conversation
from shapemind.agent.prompts import system_prompt
from shapemind.tools.result import ToolResult

WINDOW = 6  # Qwen always gets the last 6 questions in full; older ones only as the list of objects


def facts(messages: list[ModelMessage]) -> str:
    """One line per object (T1, K1 …), numbers taken from the ToolResults in the stored chat.
    A triangle's line also names its circumcircle; the last line names the most recent triangle."""
    calls: dict[
        str, ToolCallPart
    ] = {}  # tool_call_id → the call (which triangle a circle is for)
    lines: dict[str, str] = {}  # id → its line, in the order the objects were made
    last_triangle = None
    for message in messages:
        for part in message.parts:
            if isinstance(part, ToolCallPart):
                calls[part.tool_call_id] = part
                continue
            if not isinstance(part, ToolReturnPart) or not isinstance(
                part.content, ToolResult
            ):
                continue
            result = part.content
            for obj_id in result.ids:  # SSA: T1 and T2 from one result
                values = []
                for key, value in result.values.items():
                    if key.startswith(f"{obj_id}."):
                        name = key.removeprefix(f"{obj_id}.")
                        exact = result.exact.get(key)
                        values.append(
                            f"{name} = {exact} ≈ {value:.2f}"
                            if exact
                            else f"{name} ≈ {value:.2f}"
                        )
                lines[obj_id] = f"{obj_id}: {', '.join(values)} ({result.summary})"
                if obj_id.startswith("T"):
                    last_triangle = obj_id
            call = calls.get(part.tool_call_id)
            if part.tool_name == "circumcircle" and result.ok and call:
                triangle_id = call.args_as_dict().get("triangle_id")
                if triangle_id in lines:
                    lines[triangle_id] += f" · circumcircle: {result.ids[0]}"
    if last_triangle:
        lines["most recent"] = f"Most recent triangle: {last_triangle}"
    return "\n".join(lines.values())


def question_starts(messages: list[ModelMessage]) -> list[int]:
    """Where each question begins: the request that holds the user's text."""
    return [
        i
        for i, message in enumerate(messages)
        if isinstance(message, ModelRequest)
        and any(isinstance(part, UserPromptPart) for part in message.parts)
    ]


def build_context(conversation: Conversation) -> list[ModelMessage]:
    """What Qwen sees before the new question. The stored chat itself never changes."""
    messages = conversation.messages
    starts = question_starts(messages=messages)
    if len(starts) <= WINDOW:  # up to follow-up 6: the whole chat
        return messages

    rules_and_objects = (
        f"{system_prompt(conversation.language)}\n\nObjects built so far (use these ids and values):\n"
        f"{facts(messages)}"
    )
    last_questions = messages[
        starts[-WINDOW] :
    ]  # one old question drops out per follow-up
    return [ModelRequest(parts=[SystemPromptPart(rules_and_objects)]), *last_questions]
