import httpx
import pytest

from shapemind.agent.loop import agent
from shapemind.api.app import app
from test_agent import call, scripted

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
    body = response.json()
    assert body["status"] == "answered"
    assert [step["tool"] for step in body["steps"]] == [
        "triangle_from_sas",
        "circumcircle",
    ]
    assert round(body["steps"][0]["result"]["values"]["c"], 2) == 6.24
    assert round(body["steps"][1]["result"]["values"]["R"], 2) == 3.61


async def test_missing_question_is_rejected():
    response = await post_chat({})
    assert response.status_code == 422
