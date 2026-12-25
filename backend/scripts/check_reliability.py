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
ASA = "triangle_from_asa"
AAS = "triangle_from_aas"
SSS = "triangle_from_sss"
SSA = "triangle_from_ssa"
CIRCLE = "circumcircle"
MEASURE = "circle_measure"
SECTOR = "circle_sector"
CHORD = "circle_chord"
TANGENT = "circle_tangent_from_point"
THROUGH = "circle_through_points"
POLYGON = "polygon_area"
BOX = "shape_box"
COMPOSE = "compose_shapes"
OVERLAP = "shape_overlap"
COVERAGE = "coverage"
PIECES = "count_pieces"
DISTANCE = "distance_midpoint"
LINE = "line_through_points"
INTERSECT = "line_intersection"
TO_LINE = "point_to_line"
QUAD = "classify_quadrilateral"
CONE = "cone"
COMPOSITE = "composite_solid"
CUBOID = "cuboid"
CYLINDER = "cylinder"
SPHERE = "sphere"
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
    (
        "A triangle has angles of 50° and 60° with a side of 8 between them. Find the other sides.",
        [ASA],
        {"a": 6.5217, "b": 7.3728, "C": 70},
        ["6.52"],
    ),
    (
        "Solve the triangle with a side of 10 and an angle of 45° at each end of that side.",
        [ASA],
        {"a": 7.0711, "b": 7.0711, "area": 25},
        ["7.07"],
    ),
    (
        "Two observers stand 100 m apart. The first sees a tree at 40° to the line between them, the second at 60°. How far is the tree from the first observer?",
        [ASA],
        {"b": 87.9385, "C": 80},
        ["87.9"],
    ),
    (
        "How far apart are the points (1, 2) and (4, 6)?",
        [DISTANCE],
        {"distance": 5},
        ["5"],
    ),
    (
        "What is the midpoint between (2, 3) and (8, 11)?",
        [DISTANCE],
        {"mid_x": 5, "mid_y": 7},
        ["5", "7"],
    ),
    (
        "A drone flies in a straight line from (0, 0) to (30, 40). How far does it fly?",
        [DISTANCE],
        {"distance": 50},
        ["50"],
    ),
    (
        "What is the equation of the line through (0, 1) and (2, 5)?",
        [LINE],
        {"slope": 2, "intercept": 1},
        ["2x"],
    ),
    (
        "What is the slope of the line through (1, 2) and (3, 8)?",
        [LINE],
        {"slope": 3, "intercept": -1},
        ["3"],
    ),
    (
        "What angle does the line through (0, 0) and (5, 5) make with the x-axis?",
        [LINE],
        {"angle": 45},
        ["45"],
    ),
    (
        "Where do the line through (0, 0) and (4, 4) and the line through (0, 4) and (4, 0) cross?",
        [INTERSECT],
        {"x": 2, "y": 2},
        ["2"],
    ),
    (
        "Do the line through (0, 0) and (4, 4) and the line through (0, 1) and (4, 5) meet?",
        [INTERSECT],
        {"angle": 0},
        ["parallel"],
    ),
    (
        "What is the angle between the line through (0, 0) and (1, 3) and the line through (0, 1) and (1, 3)?",
        [INTERSECT],
        {"angle": 8.1301},
        ["8.1"],
    ),
    (
        "How far is the point (0, 4) from the line through (0, 0) and (4, 4)?",
        [TO_LINE],
        {"distance": 2.8284},
        ["2.8"],
    ),
    (
        "A straight road runs through (0, 0) and (10, 0). A house stands at (3, 7). How far is the house from the road?",
        [TO_LINE],
        {"distance": 7},
        ["7"],
    ),
    (
        "Which point on the line through (3, 0) and (3, 1) is closest to the point (2, 5)?",
        [TO_LINE],
        {"foot_x": 3, "foot_y": 5},
        ["3", "5"],
    ),
    (
        "I put fence posts at (0, 0), (6, 0), (6.2, 4) and (0, 4). Is it a real rectangle?",
        [QUAD],
        {"is_trapezoid": 1, "B": 92.8624},
        ["trapez"],
    ),
    (
        "What kind of quadrilateral has the corners (0, 0), (5, 0), (8, 4) and (3, 4)?",
        [QUAD],
        {"is_rhombus": 1},
        ["rhombus"],
    ),
    (
        "A floor has corners (0, 0), (0, 3), (5, 3) and (5, 0). Are its corners really right angles?",
        [QUAD],
        {"is_rectangle": 1, "A": 90},
        ["90"],
    ),
    (
        "An ice-cream cone is 10 cm tall with a 3 cm radius at the top. How much ice cream fits inside, and how much wafer is it made of?",
        [CONE],
        {"volume": 94.2478, "lateral": 98.3975},
        ["94", "98"],
    ),
    (
        "A cone has radius 5 and height 12. What is its slant height and its total surface area?",
        [CONE],
        {"slant": 13, "surface": 282.7433},
        ["13", "282"],
    ),
    (
        "A grain silo is a cylinder with a 3 m radius and 10 m height, with a cone roof 2 m high. How much grain fits inside?",
        [CYLINDER, CONE, COMPOSITE],
        {"volume": 301.5929},
        ["301"],
    ),
    (
        "A cube with side 10 has a round hole of radius 2 drilled straight through it. What volume is left?",
        [CUBOID, CYLINDER, COMPOSITE],
        {"volume": 874.3363},
        ["874"],
    ),
    (
        "What is the volume of a box 4 long, 3 wide and 5 high?",
        [CUBOID],
        {"volume": 60, "surface": 94},
        ["60"],
    ),
    (
        "A room is 5 m long, 4 m wide and 3 m high. How much air does it hold?",
        [CUBOID],
        {"volume": 60},
        ["60"],
    ),
    (
        "How long is the space diagonal of a cuboid with sides 2, 3 and 6?",
        [CUBOID],
        {"space_diagonal": 7},
        ["7"],
    ),
    (
        "Volume of a cylinder with radius 3 and height 10?",
        [CYLINDER],
        {"volume": 282.7433},
        ["282.74"],
    ),
    (
        "A can has a diameter of 8 and a height of 12. How much does it hold?",
        [CYLINDER],
        {"r": 4, "volume": 603.1858},
        ["603.19"],
    ),
    (
        "What is the total surface area of a closed round tank with radius 2 and height 5?",
        [CYLINDER],
        {"surface": 87.9646},
        ["87.96"],
    ),
    (
        "Volume of a ball with radius 6?",
        [SPHERE],
        {"volume": 904.7787},
        ["904.78"],
    ),
    (
        "What is the surface area of a sphere with diameter 10?",
        [SPHERE],
        {"r": 5, "surface": 314.1593},
        ["314.16"],
    ),
    (
        "A globe has a radius of 15 cm. What is its surface area?",
        [SPHERE],
        {"surface": 2827.4334},
        ["827.43"],
    ),
    (
        "Triangle with angle A = 50°, angle B = 60° and side a = 8. Find the other sides.",
        [AAS],
        {"b": 9.0441, "c": 9.8135},
        ["9.04", "9.81"],
    ),
    (
        "Two angles of a triangle are 30 and 60 degrees. The side opposite the 30 degree angle is 5. How long is the side opposite the third angle?",
        [AAS],
        {"c": 10},
        ["10"],
    ),
    (
        "A triangle has angles of 40° and 75°. The side facing the 40° angle is 12 cm. How long is the side facing the 75° angle?",
        [AAS],
        {"b": 18.0326},
        ["18.03"],
    ),
    (
        "I stand 13 m from the centre of a round tower with a 5 m radius. How far is it to the edge I can see, and how much of the tower can I see?",
        [TANGENT],
        {"tangent_length": 12, "visible_angle": 134.7603},
        ["12"],
    ),
    (
        "A point is 10 from the centre of a circle with radius 6. How long is the tangent from the point to the circle?",
        [TANGENT],
        {"tangent_length": 8},
        ["8"],
    ),
    (
        "I stand 3 m from the centre of a round tower with a 5 m radius. How far is it to the edge I can see?",
        [TANGENT],
        {},
        ["inside"],
    ),
    (
        "Three villages are at (0, 0), (8, 0) and (2, 6) km. Where should a phone mast stand so it is equally far from all three, and how far must its signal reach?",
        [THROUGH],
        {"center_x": 4, "center_y": 2, "r": 4.4721},
        ["4.47"],
    ),
    (
        "Find the centre and radius of the circle through (0, 0), (6, 0) and (0, 8).",
        [THROUGH],
        {"center_x": 3, "center_y": 4, "r": 5},
        ["5"],
    ),
    (
        "What is the circle through the points (0, 0), (1, 1) and (2, 2)?",
        [THROUGH],
        {},
        ["line"],
    ),
    (
        "Plot A has corners (0,0), (8,0), (8,5) and (0,5). Plot B is the triangle with corners (4,2), (12,2) and (6,9). How much area do they share?",
        [POLYGON, POLYGON, OVERLAP],
        {"area": 10.7143},
        ["10.71"],
    ),
    (
        "One rug covers the rectangle from x=0 to x=6 and y=0 to y=4. A second rug covers x=4 to x=9 and y=2 to y=5. How big is the area where they overlap?",
        [BOX, BOX, OVERLAP],
        {"area": 4},
        ["4"],
    ),
    (
        "One square has corners (0,0), (2,0), (2,2), (0,2), another has corners (5,0), (7,0), (7,2), (5,2). What area do they share?",
        [POLYGON, POLYGON, OVERLAP],
        {},
        ["not"],
    ),
    (
        "My living room is 12 × 8 m. The Wi-Fi router is in the middle and reaches 6 m. How much of the room has no signal?",
        [BOX, COVERAGE],
        {"percent": 8.0034},
        ["7.68"],
    ),
    (
        "A lawn is a 10 by 10 square. A sprinkler in its lower-left corner reaches 10 m. How much of the lawn stays dry?",
        [BOX, COVERAGE],
        {"percent": 21.4605},
        ["21.46"],
    ),
    (
        "A room is 4 by 3 metres. A router in the middle reaches 5 m. How much of the room has no signal?",
        [BOX, COVERAGE],
        {"percent": 0},
        ["0"],
    ),
    (
        "My floor is 30 square metres. How many 50 × 50 cm tiles do I need, plus 10 % spare?",
        [PIECES],
        {"pieces": 120, "pieces_with_spare": 132},
        ["132", "estimat"],
    ),
    (
        "How many boards of 2 by 1 cover a rectangle of 10 by 6?",
        [BOX, PIECES],
        {"pieces": 30},
        ["30"],
    ),
    (
        "An L-shaped floor is made of a 6 × 4 m part and a 3 × 2 m part. How many 50 × 50 cm tiles do I need, plus 10 % spare?",
        [BOX, BOX, COMPOSE, PIECES],
        {"pieces": 120, "pieces_with_spare": 132},
        ["132"],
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
