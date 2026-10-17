# Decisions

Small choices made while building, one line each. The old UI-first plan is in [archive/docs/PLAN.md](../archive/docs/PLAN.md).

| Date | Decision | Why |
|---|---|---|
| 2026-10-08 | **FINAL: the frontend never translates the answer.** The answer, including the tool-card lines, arrives as text in the selected language and is shown as it is. The frontend translates only its own UI (buttons, headings, top bar) with `ui.json`. Not to be discussed again. | Ritesh |
| 2026-10-07 | The venv is created with `py -3.12`, not `python` | `python` on this PC is 3.14; the plan says 3.12 |
| 2026-10-07 | **(Outdated 2026-10-12: no Makefile now.)** `make` is GNU Make 4.4.1 from winget (`ezwinports.make`); Makefile recipes run in cmd.exe, so paths use backslashes | No `sh` on PATH |
| 2026-10-07 | **(Outdated 2026-10-12: old backend removed.)** Dev dependency `httpx2` instead of `httpx` | Starlette's TestClient warns that `httpx` is deprecated |
| 2026-10-07 | Spec bundle moved: spec and screenshots to `docs/`, mockup to `reference-mockup/`; bundle README deleted | Layout from spec §7 |
| 2026-10-07 | `.venv`, `node_modules`, caches and `.env` are not committed | Rebuilt by `make install`; repo goes public in Phase 7 |
| 2026-10-07 | **(UI: revisit when we plan the UI.)** i18next's built-in `Intl` number formatting instead of the ICU plugin (spec §5) | One less library; same 8.40 / 8,40 result |
| 2026-10-08 | **(UI: revisit when we plan the UI.)** **Language rule:** (1) the user selects a language in the switcher first; (2) we assume the question is in that language and never detect it; (3) the answer comes in that language, and the whole answer stays in it (answer text, tool-card result lines, drawing labels, result cards) even if the switcher changes later; (4) after the reply, the user may ask us to translate it into another language (how they ask: decided later) | Ritesh: less complexity; the user tells us their language (changes spec §12A.2 and rule 11) |
| 2026-10-08 | **(UI: revisit when we plan the UI.)** Scene JSON has 12 shape types (spec §8.3) as building blocks; a new type can be added later | Covers the 5 screenshots and the 3 MVP problems |
| 2026-10-08 | **(UI: revisit when we plan the UI.)** **Decorations:** drawn recipes where the size matters (tree, sun, ground, ladder, building); **every other kind is drawn as an emoji** (cycle 🚲, train 🚆, moon 🌙 …) at a size in drawing units that scales with zoom | Any object can appear without new code; emoji looking slightly different per OS is acceptable |
| 2026-10-08 | **(UI: revisit when we plan the UI.)** **Scene JSON has one source of truth.** Phase 1: TypeScript types written by hand in `frontend/src/scene/types.ts` (no Python tools yet). Phase 2: the format is written once as Pydantic models in Python, and the TypeScript file is **generated** from them (Pydantic → JSON Schema → `json-schema-to-typescript`), replacing the hand-written one | Avoids writing and maintaining the same format twice |
| 2026-10-08 | **(UI: revisit when we plan the UI.)** Scene JSON basics: every shape has an `id`; colours by **role** (primary, secondary, result, construction, highlight, muted), mapped to colours in one browser table; decorations use their own natural colours; labels are plain text; a `step` number per shape for step-by-step drawing | Agreed with Ritesh |
| 2026-10-11 | Tools compute exactly, but return an exact form only if its pretty text is ≤ 12 characters; otherwise decimal only | Readable cards (e.g. relay inputs 4.2/6.5 give a long exact form); limit can be tuned later |
| 2026-10-07 | **(UI: revisit when we plan the UI.)** Inter font from the `@fontsource-variable/inter` npm package; monospace falls back to Consolas (no DejaVu Sans Mono on Windows) | Works offline; looks similar to the screenshots |
| 2026-10-12 | **Restart:** old work moved to `archive/`; a real (not throwaway) POC comes first = the relay slice, AI only, no UI | We did not know whether the AI can deliver; build the riskiest part first |
| 2026-10-12 | Local LM Studio `qwen/qwen3.5-9b` only | Also tests whether a small local model can do agentic work; keeps cost under control |
| 2026-10-12 | Tools pass objects by **id** via a per-question workspace (`T1`, `K1`) | The LLM never copies long numbers; real chaining |
| 2026-10-12 | Every tool returns `ToolResult` (`ok`, `summary`, `values`, `exact`, `ids`, `warnings`, `error`); no drawing data yet | One predictable shape for the agent and later the UI |
| 2026-10-12 | The agent loop is first built by hand with the `openai` package (A), then moved to a framework (B) | Learn what an agent loop is before a framework hides it |
| 2026-10-12 | `run()` returns `AgentRun` (`question`, `model`, `steps`, `answer`, `status`, `duration_ms`) | One structured result per question, for the UI and reliability checks |
| 2026-10-12 | Next tool: `triangle_from_sss` | Reliability test: Qwen only recognises famous right triangles (3-4-5, 20-21-29) by memory |
