# ShapeMind

Ask a geometry or trigonometry question in plain words. A local LLM chooses and chains
Python maths tools, and you get the answer, the tool calls and a drawing.

**The rule behind it: the LLM never calculates.** It plans; every number comes from a tool result.

> Work in progress, built as a learning project and demo.

## Screenshots

| Triangle and circumcircle | Two solutions (SSA) |
|---|---|
| [![SAS triangle with its circumcircle](docs/images/sas-circumcircle.png)](docs/images/sas-circumcircle.png) | [![Two triangles fit the data](docs/images/ssa-two-triangles.png)](docs/images/ssa-two-triangles.png) |

| German | French |
|---|---|
| [![The answer in German](docs/images/sas-german.png)](docs/images/sas-german.png) | [![The answer in French](docs/images/sas-french.png)](docs/images/sas-french.png) |

## Developed

| Feature | Details |
|---|---|
| Agent with tool chaining | Triangles from SAS, SSS and SSA (including two solutions), circumcircle |
| Follow-up questions | "Now make the angle 90°", with compacting for long chats |
| UI | Tool cards, drawing and result cards for SAS + circumcircle and SSA |
| Languages | English, German, French, tested on the SAS and SSA questions |
| Calculations, not yet connected to the agent | Triangle from ASA · circle measures, sector, chord · polygon area, rectangle, combined shapes · distance and midpoint, line through two points · cuboid, cylinder, sphere |

## Planned

1. **Small-context agent design:** token budget, topic router, structured parameter
   extraction, per-topic tools and follow-up memory.
2. **Simple questions end to end:** 14 questions across all five topics through the local model.
3. **Drawing, cards and UI** for the newly connected calculations.
4. **Real-life stories**, with more methods:
   - Triangles: AAS
   - Circles: tangents, circle through three points
   - Shapes: overlap, coverage, piece counting
   - Coordinates: line intersection, point-to-line distance, quadrilaterals
   - 3D solids: cone, composite solids

## How it works

1. The React UI sends the question to a FastAPI backend.
2. A Pydantic AI agent asks the local model which tool to call.
3. The tool (SymPy) computes and stores the object under a short id such as `T1`.
   Later tools refer to that id, so the model never copies long numbers.
4. The backend returns the answer, the real tool calls and the drawing data.
5. The UI draws it with JSXGraph.

To fit a small context window, long chats are compacted: the model gets a list of the
objects built so far, written by code, plus the last 6 questions.

## Tech stack

- **Backend:** Python 3.12, Pydantic AI, FastAPI, SymPy, Shapely
- **Frontend:** React, TypeScript, Vite, JSXGraph, i18next
- **Model:** `qwen/qwen3.5-9b`, running locally in [LM Studio](https://lmstudio.ai)

## Run it

You need Python 3.12, Node.js (20.19+ or 22.12+) and LM Studio with `qwen/qwen3.5-9b`
loaded and its server running on `http://localhost:1234`.

Backend (Windows PowerShell):

```powershell
cd backend
py -3.12 -m venv .venv
.venv\Scripts\activate
pip install -e ".[dev]"
uvicorn shapemind.api.app:app --port 8000
```

Frontend, in a second terminal:

```powershell
cd frontend
npm install
npm run dev
```

Open http://localhost:5173 and try:
*"Triangle with a = 7, b = 10 and angle A = 40°. Solve it."*

Without the UI (from `backend/`):

```powershell
python -X utf8 -m shapemind.agent "Triangle with sides 3, 4 and 6. What is its area?"
```

## Tests

From `backend/`:

```powershell
python -X utf8 -m pytest -q                    # no model needed
python -X utf8 scripts\check_reliability.py    # needs LM Studio
```

## License

[MIT](LICENSE) © 2026 Ritesh Totlani
