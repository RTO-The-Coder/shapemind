from shapemind.agent.loop import run
from shapemind.agent.models import AgentRun

RUNS = 2  # how often each question is asked


def check(agent_run: AgentRun, tools: list[str], values: dict[str, float]) -> bool:
    """True if the agent called exactly these tools and the results hold these values."""
    called = [step.tool for step in agent_run.steps]
    if called != tools:
        return False

    found = {}
    for step in agent_run.steps:
        found.update(step.result.values)  # collect all values from all tool results

    return all(
        abs(found.get(name, float("nan")) - expected) < 0.01
        for name, expected in values.items()
    )


SAS = "triangle_from_sas"
SSS = "triangle_from_sss"
CIRCLE = "circumcircle"
RELAY = {"c": 6.5588, "R": 3.4482}

# (question, tools the agent must call in order, values the results must hold)
CASES = [
    (
        "Triangle with sides 4.2 and 6.5 and 72 degrees between them. Find the third side and the circumcircle.",
        [SAS, CIRCLE],
        RELAY,
    ),
    (
        "Two sides of a triangle are 4.2 and 6.5, the angle between them is 72°. How long is the third side, and what is the radius of the circumcircle?",
        [SAS, CIRCLE],
        RELAY,
    ),
    (
        "Two hikers leave camp at the same time. One walks 4.2 km, the other 6.5 km, and the angle between their paths is 72°. How far apart are they? A relay station must be equally far from the camp and both hikers. Where is it, and what range does it need?",
        [SAS, CIRCLE],
        RELAY,
    ),
    (
        "Sides 9 and 11 with 40 degrees between them. How long is the third side?",
        [SAS],
        {"c": 7.0939},
    ),
    (
        "Triangle with sides 3, 4 and 6. What is its area?",
        [SSS],
        {"area": 5.3327},
    ),
    (
        "Triangle with sides 20, 21 and 30. What is its area?",
        [SSS],
        {"area": 209.4814},
    ),
    (
        "Triangle with sides 20, 21 and 29. What is its area?",
        [SSS],
        {"area": 210},
    ),
    (
        "The sides of a triangle are 65, 33 and 56. Find the area.",
        [SSS],
        {"area": 924},
    ),
    (
        "A triangle has sides 2.8, 4.5 and 5.3. How big is its area?",
        [SSS],
        {"area": 6.3},
    ),
]

passed = 0
total = 0

for question, tools, values in CASES:
    print("\n" + "=" * 80)
    print("QUESTION:", question)
    for i in range(RUNS):
        agent_run = run(question=question)
        ok = check(agent_run=agent_run, tools=tools, values=values)
        total += 1
        passed += ok

        called = [step.tool for step in agent_run.steps]
        verdict = "PASS" if ok else "FAIL"
        print(
            f"\n--- run {i + 1}: {verdict}  ({agent_run.duration_ms / 1000:.0f} s, status {agent_run.status})"
        )
        print("TOOLS: ", called or "none")
        print("ANSWER:", agent_run.answer)

print("\n" + "=" * 80)
print(f"Number checks passed: {passed} / {total}")
