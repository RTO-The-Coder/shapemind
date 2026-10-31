import asyncio

from check_reliability import CIRCLE, SAS, SCENARIO_1, SSA, SSS, check
from shapemind.agent.conversation import Conversation
from shapemind.agent.loop import run

RUNS = 2  # how often the whole chain is run

# Question 1, then 40 follow-ups in ONE conversation.
# (question, tools the agent must call in order, values the results must hold, phrases the answer must contain)
CHAIN = [
    (
        "Triangle with sides 5 and 7 and a 60° angle between them. Find the missing side, the angles, the area, and draw its circumcircle.",
        [SAS, CIRCLE],
        SCENARIO_1,
        [],
    ),
    # a change repeats the whole task: new triangle AND its circumcircle (Ritesh, 2026-10-30)
    (
        "Now make the angle 90°.",
        [SAS, CIRCLE],
        {"T2.c": 8.6023, "T2.area": 17.5, "K2.R": 4.3012},
        [],
    ),
    ("Draw its circumcircle.", [], {}, ["4.30"]),  # K2 exists already: no new tool call
    ("What was the area of the first triangle?", [], {}, ["15.16"]),
    (
        "In the right-angled one, make side b 10.",
        [SAS, CIRCLE],
        {"T3.c": 11.1803, "T3.area": 25, "K3.R": 5.5902},
        [],
    ),
    (
        "And with an angle of 30°?",
        [SAS, CIRCLE],
        {"T4.c": 6.1966, "T4.area": 12.5, "K4.R": 6.1966},
        [],
    ),
    (
        "Go back to the first triangle and change the angle to 45°.",
        [SAS, CIRCLE],
        {"T5.c": 4.9500, "T5.area": 12.3744, "K5.R": 3.5002},
        [],
    ),
    ("Which of the triangles so far has the largest area?", [], {}, ["25"]),
    (
        "New triangle with sides 5, 7 and 8. What is its area?",
        [SSS],
        {"T6.area": 17.3205},
        [],
    ),
    ("Draw its circumcircle.", [CIRCLE], {"K6.R": 4.0415}, []),
    ("What were the angles of the very first triangle?", [], {}, ["43.90", "76.10"]),
    (
        "Now a = 7, b = 10 and angle A = 40°. Solve it.",
        [SSA],
        {"T7.c": 10.4322, "T8.c": 4.8887},
        ["10.43", "4.89"],
    ),
    (
        "Draw the circumcircle of the second of those two.",
        [CIRCLE],
        {"K7.R": 5.4450},
        [],
    ),
    ("What was side c of the first triangle again?", [], {}, ["6.24"]),
    ("Change a to 12.", [SSA, CIRCLE], {"T9.c": 17.7937, "K8.R": 9.3343}, ["17.79"]),
    ("What was the circumradius of the 90° triangle?", [], {}, ["4.30"]),
    (
        "Make both given sides of the first triangle 1 longer.",
        [SAS, CIRCLE],
        {"T10.c": 7.2111, "T10.area": 20.7846, "K9.R": 4.1633},
        [],
    ),
    ("Triangle with sides 3, 4 and 5. What is its area?", [SSS], {"T11.area": 6}, []),
    ("And its circumcircle?", [CIRCLE], {"K10.R": 2.5}, []),
    ("How many triangles have we built so far?", [], {}, ["11"]),
    (
        "Summarise the first triangle and its circle once more.",
        [],
        {},
        ["6.24", "15.16", "3.61"],
    ),
    # follow-ups 21–40: well past the old limit (full history broke at 22)
    (
        "Now make the angle of the first triangle 120°.",
        [SAS, CIRCLE],
        {"T12.c": 10.4403, "T12.area": 15.1554, "K11.R": 6.0277},
        [],
    ),
    ("What is the area of the 3-4-5 triangle?", [], {}, ["6"]),
    (
        "Triangle with sides 6, 6 and 6. Find its area and its circumcircle.",
        [SSS, CIRCLE],
        {"T13.area": 15.5885, "K12.R": 3.4641},
        [],
    ),
    ("Make the sides 9.", [SSS, CIRCLE], {"T14.area": 35.0740, "K13.R": 5.1962}, []),
    ("Which triangle has the biggest circumradius so far?", [], {}, ["9.33"]),
    (
        "Triangle with a = 5, b = 10 and angle A = 30°. Solve it.",
        [SSA],
        {"T15.c": 8.6603},
        ["8.66"],
    ),
    ("Draw its circumcircle.", [CIRCLE], {"K14.R": 5}, []),
    (
        "What was the third side of the 90° triangle with sides 5 and 7?",
        [],
        {},
        ["8.60"],
    ),
    (
        "Sides 9 and 11 with 40 degrees between them. How long is the third side?",
        [SAS],
        {"T16.c": 7.0939},
        [],
    ),
    ("And the angles?", [], {}, ["54.64", "85.36"]),
    (
        "Make the angle 50°.",
        [SAS],
        {"T17.c": 8.6445},
        [],
    ),  # the task of the question before: no circle asked
    (
        "Triangle with sides 1, 2 and 10. What is its area?",
        [SSS],
        {},
        [],
    ),  # impossible: no id
    (
        "Triangle with a = 3, b = 10 and angle A = 40°. Solve it.",
        [SSA],
        {"solution_count": 0},
        ["no triangle"],
    ),
    ("What was the area of triangle T7?", [], {}, ["33.53"]),
    ("What was the radius of the circumcircle of T6?", [], {}, ["4.04"]),
    (
        "Triangle with sides 7, 8 and 9. Find the area and draw the circumcircle.",
        [SSS, CIRCLE],
        {"T18.area": 26.8328, "K15.R": 4.6957},
        [],
    ),
    (
        "Make the longest side 10.",
        [SSS, CIRCLE],
        {"T19.area": 27.8107, "K16.R": 5.0340},
        [],
    ),
    ("How many circles have we drawn so far?", [], {}, ["16"]),
    ("List the ids of all right-angled triangles.", [], {}, ["T2", "T3", "T11", "T15"]),
    (
        "Summarise the very first triangle and its circle one last time.",
        [],
        {},
        ["6.24", "15.16", "3.61"],
    ),
]


async def run_chain() -> int:
    """Ask the whole chain in one conversation; return how many questions passed."""
    conversation = Conversation()
    passed = 0

    for n, (question, tools, values, phrases) in enumerate(CHAIN):
        agent_run = await run(question=question, conversation=conversation)
        ok = check(agent_run=agent_run, tools=tools, values=values, phrases=phrases)
        passed += ok

        verdict = "PASS" if ok else "FAIL"
        print(
            f"\n--- {n:2}: {verdict}  ({agent_run.duration_ms / 1000:.0f} s, "
            f"{agent_run.max_tokens_in} max / {agent_run.tokens_in} total tokens, {agent_run.status})"
        )
        print("Q:     ", question)
        print("TOOLS: ", [step.tool for step in agent_run.steps] or "none")
        print("ANSWER:", agent_run.answer)

    return passed


async def main() -> None:
    for i in range(
        RUNS
    ):  # one event loop for all runs: the model's HTTP client is bound to it
        print("\n" + "=" * 80)
        print(f"CHAIN RUN {i + 1}")
        passed = await run_chain()
        print(f"\nRun {i + 1}: {passed} / {len(CHAIN)} passed")


asyncio.run(main=main())
