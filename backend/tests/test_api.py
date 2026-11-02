import httpx
import pytest

from shapemind.agent.loop import agent
from shapemind.api.app import app
from test_agent import call, scripted

from pydantic_ai.messages import ModelResponse, TextPart

pytestmark = pytest.mark.anyio


async def post_chat(body: dict) -> httpx.Response:
    """Call POST /api/chat in memory: no server, no port."""
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        return await client.post("/api/chat", json=body)


async def test_chat_returns_agent_run_json():
    fake = scripted(
        call("triangle_from_sas", a=5, angle_c_deg=60, b=7),
        call("circumcircle", triangle_id="T1"),
    )
    with agent.override(model=fake):
        response = await post_chat({"question": "screenshot 1"})

    assert response.status_code == 200
    body = response.json()["run"]
    assert body["status"] == "answered"
    assert [step["tool"] for step in body["steps"]] == [
        "triangle_from_sas",
        "circumcircle",
    ]
    assert round(body["steps"][0]["result"]["values"]["T1.c"], 2) == 6.24
    assert round(body["steps"][1]["result"]["values"]["K1.R"], 2) == 3.61


async def test_missing_question_is_rejected():
    response = await post_chat({})
    assert response.status_code == 422


async def test_follow_up_continues_the_conversation():
    fake = scripted(
        call("triangle_from_sas", a=5, angle_c_deg=60, b=7),  # question 1
        ModelResponse(parts=[TextPart("Done.")]),  # question 1's answer
        call("triangle_from_sas", a=5, angle_c_deg=90, b=7),  # the follow-up
    )
    with agent.override(model=fake):
        first = (await post_chat({"question": "screenshot 1"})).json()
        follow_up = (
            await post_chat(
                {
                    "question": "Now make the angle 90°.",
                    "conversation_id": first["conversation_id"],
                }
            )
        ).json()

    assert follow_up["conversation_id"] == first["conversation_id"]
    steps = follow_up["run"]["steps"]
    assert [step["result"]["ids"] for step in steps] == [["T2"]]  # only its own step
    assert round(steps[0]["result"]["values"]["T2.c"], 2) == 8.60  # √74


async def test_unknown_conversation_starts_a_new_one():
    fake = scripted(call("triangle_from_sas", a=5, angle_c_deg=60, b=7))
    with agent.override(model=fake):
        response = await post_chat(
            {"question": "screenshot 1", "conversation_id": "lost-after-restart"}
        )

    body = response.json()
    assert body["conversation_id"] != "lost-after-restart"  # the server's own new id
    assert body["run"]["steps"][0]["result"]["ids"] == ["T1"]  # fresh workspace


async def test_turn_has_what_the_screen_needs():
    fake = scripted(
        call("triangle_from_sas", a=5, angle_c_deg=60, b=7),
        call("circumcircle", triangle_id="T1"),
    )
    with agent.override(model=fake):
        turn = (await post_chat({"question": "screenshot 1"})).json()["turn"]

    assert turn["title"] == "Solve a triangle + circumcircle"
    assert turn["subtitle"] == "multi-step tool chaining"
    assert [call["library"] for call in turn["toolCalls"]] == [
        "sympy",
        "sympy",
    ]  # camelCase, like the old UI
    assert [card["value"] for card in turn["cards"]] == [
        "6.24",
        "43.9° · 76.1° · 60°",
        "15.16",
        "3.61",
    ]
    assert len(turn["scene"]["objects"]) == 14
    assert any(
        shape.get("from") == "K1.O" for shape in turn["scene"]["objects"]
    )  # "from", not "from_"


async def test_follow_up_circle_of_earlier_triangle():
    fake = scripted(
        call(
            "triangle_from_sas", a=5, angle_c_deg=60, b=7
        ),  # question 1: triangle only
        ModelResponse(parts=[TextPart("Done.")]),
        call(
            "circumcircle", triangle_id="T1"
        ),  # follow-up: "now draw its circumcircle"
    )
    with agent.override(model=fake):
        first = (await post_chat({"question": "triangle only"})).json()
        turn = (
            await post_chat(
                {
                    "question": "Now draw its circumcircle.",
                    "conversation_id": first["conversation_id"],
                }
            )
        ).json()["turn"]

    assert [card["label"] for card in turn["cards"]] == [
        "Circumradius"
    ]  # only this turn's result
    ids = [shape["id"] for shape in turn["scene"]["objects"]]
    assert (
        "T1" in ids and "K1" in ids
    )  # the old triangle is drawn again with its circle
