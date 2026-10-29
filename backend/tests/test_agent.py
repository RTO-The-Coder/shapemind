import pytest
from pydantic_ai.messages import ModelMessage, ModelResponse, TextPart, ToolCallPart
from pydantic_ai.models.function import AgentInfo, FunctionModel

from shapemind.agent.loop import MAX_TURNS, agent, run

pytestmark = pytest.mark.anyio  # every test in this file runs in an event loop


def call(tool: str, **args) -> ModelResponse:
    """A fake LLM reply that asks for one tool."""
    return ModelResponse(parts=[ToolCallPart(tool, args=args)])


def scripted(*replies: ModelResponse) -> FunctionModel:
    """A fake LLM: gives these replies in order, then the final answer "Done."."""

    def reply(messages: list[ModelMessage], info: AgentInfo) -> ModelResponse:
        turn = sum(isinstance(m, ModelResponse) for m in messages)  # replies so far
        if turn < len(replies):
            return replies[turn]
        return ModelResponse(parts=[TextPart("Done.")])

    return FunctionModel(reply)


async def test_relay_chain():
    fake = scripted(
        call("triangle_from_sas", a=4.2, angle_c_deg=72, b=6.5),
        call("circumcircle", triangle_id="T1"),
    )
    with agent.override(model=fake):
        agent_run = await run("relay question")

    assert agent_run.status == "answered"
    assert agent_run.answer == "Done."
    assert [step.tool for step in agent_run.steps] == [
        "triangle_from_sas",
        "circumcircle",
    ]
    assert agent_run.steps[1].result.ids == ["K1"]


async def test_unknown_tool_and_bad_arguments_do_not_crash():
    fake = scripted(call("square_root", x=4), call("triangle_from_sas", a="big", b=6.5))
    with agent.override(model=fake):
        agent_run = await run("bad calls")

    assert agent_run.status == "answered"
    assert [step.result.ok for step in agent_run.steps] == [False, False]


async def test_model_that_never_stops_is_stopped():
    def forever(messages: list[ModelMessage], info: AgentInfo) -> ModelResponse:
        return call("triangle_from_sas", a=3, angle_c_deg=60, b=4)

    with agent.override(model=FunctionModel(function=forever)):
        agent_run = await run("endless")

    assert agent_run.status == "stopped"
    assert len(agent_run.steps) == MAX_TURNS
