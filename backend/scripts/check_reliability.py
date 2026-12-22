import asyncio
import sys

from shapemind.agent.conversation import Conversation
from shapemind.agent.loop import run
from shapemind.agent.models import AgentRun
from shapemind.present.texts import Language

RUNS = 2  # how often each question is asked


def check(
    agent_run: AgentRun, tools: list[str], values: dict[str, float], phrases: list[str]
) -> bool:
    """True if the agent called exactly these tools, the results hold these values
    (by name, any id) and the answer contains these phrases (upper/lower case ignored)."""
    called = [step.tool for step in agent_run.steps]
    if called != tools:
        return False

    answer = agent_run.answer.lower()
    if not all(phrase.lower() in answer for phrase in phrases):
        return False

    found = []
    for step in agent_run.steps:
        for key, value in step.result.values.items():
            found.append((key.split(".")[-1], value))

    for key, expected in values.items():
        name = key.split(".")[-1]
        if not any(n == name and abs(v - expected) < 0.01 for n, v in found):
            return False

    return True


SAS = "triangle_from_sas"
SSS = "triangle_from_sss"
SSA = "triangle_from_ssa"
CIRCLE = "circumcircle"
MEASURE = "circle_measure"
SECTOR = "circle_sector"
CHORD = "circle_chord"
POLYGON = "polygon_area"
BOX = "shape_box"
COMPOSE = "compose_shapes"
SCENARIO_1 = {  # spec §16.1
    "T1.c": 6.2450,
    "T1.A": 43.8979,
    "T1.B": 76.1021,
    "T1.C": 60,
    "T1.area": 15.1554,
    "K1.R": 3.6056,
    "K1.center_x": 3.5,
    "K1.center_y": 0.8660,
}
SCENARIO_5 = {  # spec §16.5
    "T1.B": 66.6742,
    "T1.C": 73.3258,
    "T1.c": 10.4322,
    "T1.area": 33.5283,
    "T2.B": 113.3258,
    "T2.C": 26.6742,
    "T2.c": 4.8887,
    "T2.area": 15.7121,
}

# (question, tools the agent must call in order, values the results must hold)
CASES = [
    (
        "Triangle with sides 5 and 7 and a 60° angle between them. Find the missing side, the angles, the area, and draw its circumcircle.",
        [SAS, CIRCLE],
        SCENARIO_1,
        [],
    ),
    (
        "Two sides of a triangle are 5 and 7, with an angle of 60 degrees between them. How long is the third side, what are the angles and the area, and where is the circumcircle and how big is it?",
        [SAS, CIRCLE],
        SCENARIO_1,
        [],
    ),
    (
        "Sides 9 and 11 with 40 degrees between them. How long is the third side?",
        [SAS],
        {"T1.c": 7.0939},
        [],
    ),
    (
        "Triangle with sides 3, 4 and 6. What is its area?",
        [SSS],
        {"T1.area": 5.3327},
        [],
    ),
    (
        "Triangle with sides 20, 21 and 30. What is its area?",
        [SSS],
        {"T1.area": 209.4814},
        [],
    ),
    (
        "Triangle with sides 20, 21 and 29. What is its area?",
        [SSS],
        {"T1.area": 210},
        [],
    ),
    (
        "The sides of a triangle are 65, 33 and 56. Find the area.",
        [SSS],
        {"T1.area": 924},
        [],
    ),
    (
        "A triangle has sides 2.8, 4.5 and 5.3. How big is its area?",
        [SSS],
        {"T1.area": 6.3},
        [],
    ),
    (
        "Triangle with a = 7, b = 10 and angle A = 40°. Solve it.",
        [SSA],
        SCENARIO_5,
        ["10.43", "4.89"],
    ),
    (
        "Two sides of a triangle are 7 and 10. The angle opposite the side of length 7 is 40 degrees. Find the triangle.",
        [SSA],
        SCENARIO_5,
        ["10.43", "4.89"],
    ),
    (
        "Triangle with a = 3, b = 10 and angle A = 40°. Solve it.",
        [SSA],
        {"solution_count": 0},
        ["no triangle"],
    ),
    (
        "Triangle with a = 12, b = 10 and angle A = 40°. Solve it.",
        [SSA],
        {"solution_count": 1, "T1.c": 17.7937},
        ["17.79"],
    ),
    (
        "Area of a circle with radius 4?",
        [MEASURE],
        {"r": 4, "area": 50.2655, "circumference": 25.1327},
        ["50.27"],
    ),
    (
        "What is the circumference of a circle with diameter 10?",
        [MEASURE],
        {"r": 5, "circumference": 31.4159},
        ["31.42"],
    ),
    (
        "A round pond has a radius of 2.5. How long is its edge?",
        [MEASURE],
        {"r": 2.5, "circumference": 15.7080},
        ["15.71"],
    ),
    (
        "Arc length for a 90° angle in a circle with radius 10?",
        [SECTOR],
        {"arc": 15.7080, "sector_area": 78.5398},
        ["15.71"],
    ),
    (
        "A pizza has a radius of 12 and is cut so each slice has a 45° angle at the centre. What is the area of one slice?",
        [SECTOR],
        {"sector_area": 56.5487, "arc": 9.4248},
        ["56.55"],
    ),
    (
        "What is the length of the curved edge of a sector with radius 6 and a 60° angle?",
        [SECTOR],
        {"arc": 6.2832, "sector_area": 18.8496},
        ["6.28"],
    ),
    (
        "Chord in a circle of radius 10, 6 away from the centre. How long?",
        [CHORD],
        {"chord": 16},
        ["16"],
    ),
    (
        "A circle has radius 5. A chord spans a 60° angle at the centre. How long is the chord?",
        [CHORD],
        {"chord": 5},
        [],
    ),
    (
        "A straight path crosses a circular pond of radius 13 and passes 5 from the centre. How long is the path?",
        [CHORD],
        {"chord": 24},
        ["24"],
    ),
    (
        "Area of the triangle with corners (0,0), (4,0) and (4,3)?",
        [POLYGON],
        {"area": 6, "perimeter": 12},
        ["6"],
    ),
    (
        "A rectangular garden has corners (0,0), (8,0), (8,5) and (0,5). What is its area?",
        [POLYGON],
        {"area": 40, "perimeter": 26},
        ["40"],
    ),
    (
        "A field has corners at (0,0), (6,0), (6,4) and (2,4), in that order. How much ground does it cover?",
        [POLYGON],
        {"area": 20},
        ["20"],
    ),
    (
        "What is the area of a rectangle 8 wide and 5 high?",
        [BOX],
        {"area": 40},
        ["40"],
    ),
    (
        "A room is 4.5 metres by 3 metres. How much floor does it have?",
        [BOX],
        {"area": 13.5},
        ["13.5"],
    ),
    (
        "A poster has width 12 and height 7. What area does it cover?",
        [BOX],
        {"area": 84},
        ["84"],
    ),
    (
        "A wall is 10 wide and 8 high and has a door 2 wide and 3 high. What area needs paint?",
        [BOX, BOX, COMPOSE],
        {"area": 74},
        ["74"],
    ),
    (
        "A wall 10 by 8 has two windows, each 2 by 2. What is the wall area without the windows?",
        [BOX, BOX, BOX, COMPOSE],
        {"area": 72},
        ["72"],
    ),
    (
        "A patio is a 6 by 4 rectangle with a separate 3 by 2 rectangle beside it. What is the total area?",
        [BOX, BOX, COMPOSE],
        {"area": 30},
        ["30"],
    ),
]

DE_Q1 = "Ein Dreieck hat die Seiten 5 und 7, der eingeschlossene Winkel beträgt 60°. Berechne die fehlende Seite, die Winkel und den Flächeninhalt und zeichne den Umkreis."
FR_Q1 = "Un triangle a deux côtés de 5 et 7, avec un angle de 60° entre eux. Calcule le côté manquant, les angles et l'aire, puis trace son cercle circonscrit."
DE_Q5 = "Dreieck mit a = 7, b = 10 und α = 40°. Löse es."
FR_Q5 = "Triangle avec a = 7, b = 10 et Â = 40°. Résous-le."

# spec §16.7: (language, questions asked in one conversation; for the LAST one: tools, values, phrases)
LOCALISED_CASES = [
    ("de", [DE_Q1], [SAS, CIRCLE], SCENARIO_1, ["6,24", "Umkreis"]),
    ("de", [DE_Q1, "Wie groß ist der Umkreisradius?"], [], {}, ["3,61"]),
    (
        "de",
        [DE_Q1, "Mach die Seite 5 zu 6."],
        [SAS, CIRCLE],
        {"T2.c": 6.5574},
        ["6,56"],
    ),
    ("fr", [FR_Q1], [SAS, CIRCLE], SCENARIO_1, ["6,24", "cercle circonscrit"]),
    ("fr", [FR_Q1, "Quel est le rayon du cercle circonscrit ?"], [], {}, ["3,61"]),
    (
        "fr",
        [FR_Q1, "Remplace le côté 5 par 6."],
        [SAS, CIRCLE],
        {"T2.c": 6.5574},
        ["6,56"],
    ),
    ("de", [DE_Q5], [SSA], SCENARIO_5, ["10,43", "4,89", "zwei"]),
    ("fr", [FR_Q5], [SSA], SCENARIO_5, ["10,43", "4,89", "deux"]),
]


async def ask(language: Language, questions: list[str]) -> AgentRun:
    """Ask the questions in one conversation; the last one's run is the one checked."""
    conversation = Conversation(language=language)
    for question in questions:
        agent_run = await run(question=question, conversation=conversation)
    return agent_run


async def main() -> None:
    """All runs in ONE event loop (asyncio.run per question can hit "Event loop is closed")."""
    english = [
        ("en", [question], tools, values, phrases)
        for question, tools, values, phrases in CASES
    ]
    passed = total = 0
    cases = english + LOCALISED_CASES
    only = set(sys.argv[1:])  # tool names, e.g. compose_shapes; none = all questions
    if only:
        cases = [case for case in cases if only & set(case[2])]  # case[2] = tools
    for language, questions, tools, values, phrases in cases:
        print("\n" + "=" * 80)
        print(f"[{language}] QUESTION:", " → ".join(questions))
        for i in range(RUNS):
            agent_run = await ask(language, questions)
            ok = check(agent_run=agent_run, tools=tools, values=values, phrases=phrases)
            ok = (
                ok and agent_run.language_ok
            )  # still the wrong language after the retry = FAIL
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
    print(f"Checks passed: {passed} / {total}")


if __name__ == "__main__":
    asyncio.run(main())
