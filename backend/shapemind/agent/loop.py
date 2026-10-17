import json
import time

from openai import OpenAI, APIError

from shapemind.agent.models import AgentRun, Step
from shapemind.agent.prompts import SYSTEM_PROMPT
from shapemind.agent.tool_specs import FUNCTIONS, TOOLS
from shapemind.tools.result import ToolResult
from shapemind.tools.workspace import Workspace

BASE_URL = "http://localhost:1234/v1"  # LM Studio
MODEL = "qwen/qwen3.5-9b"
MAX_TURNS = 10  # safety limit: LLM calls per question

client = OpenAI(base_url=BASE_URL, api_key="no-key")  # LM Studio ignores the key


def call_tool(ws: Workspace, name: str, arguments: str) -> ToolResult:
    """Run the tool the LLM asked for. Mistakes go back to the LLM as an error result."""
    function = FUNCTIONS.get(name)
    if function is None:
        return ToolResult(
            ok=False, summary="Unknown tool", error=f"There is no tool called '{name}'."
        )

    try:
        args = json.loads(arguments)
        return function(ws, **args)
    except (json.JSONDecodeError, TypeError) as e:
        return ToolResult(
            ok=False, summary="Bad arguments", error=f"Bad arguments for {name}: {e}"
        )


def run(question: str) -> AgentRun:
    started = time.perf_counter()
    agent_run = AgentRun(
        question=question, model=MODEL, answer="Stopped: too many steps."
    )
    ws = Workspace()  # fresh workspace for every question
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": question},
    ]

    try:
        for _ in range(MAX_TURNS):
            reply = client.chat.completions.create(
                model=MODEL, messages=messages, tools=TOOLS, temperature=0
            )
            message = reply.choices[0].message
            messages.append(message)

            if not message.tool_calls:  # plain text = final answer
                agent_run.status = "answered"
                agent_run.answer = message.content or ""
                break

            for call in message.tool_calls:  # the LLM wants tools: run each one
                result = call_tool(
                    ws=ws, name=call.function.name, arguments=call.function.arguments
                )
                agent_run.steps.append(
                    Step(
                        n=len(agent_run.steps) + 1,
                        tool=call.function.name,
                        arguments=call.function.arguments,
                        result=result,
                    )
                )
                messages.append(
                    {
                        "role": "tool",
                        "tool_call_id": call.id,
                        "content": result.model_dump_json(),
                    }
                )
    except APIError as e:
        agent_run.status = "error"
        agent_run.answer = f"Could not get a reply from the model: {e}"

    agent_run.duration_ms = round((time.perf_counter() - started) * 1000)
    return agent_run
