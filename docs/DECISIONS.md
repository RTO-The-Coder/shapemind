# Decisions

Small choices made while building, one line each. Big ones are in [PLAN.md](PLAN.md).

| Date | Decision | Why |
|---|---|---|
| 2026-10-07 | The venv is created with `py -3.12`, not `python` | `python` on this PC is 3.14; the plan says 3.12 |
| 2026-10-07 | `make` is GNU Make 4.4.1 from winget (`ezwinports.make`); Makefile recipes run in cmd.exe, so paths use backslashes | No `sh` on PATH |
| 2026-10-07 | Dev dependency `httpx2` instead of `httpx` | Starlette's TestClient warns that `httpx` is deprecated |
| 2026-10-07 | Spec bundle moved: spec and screenshots to `docs/`, mockup to `reference-mockup/`; bundle README deleted | Layout from spec §7 |
| 2026-10-07 | `.venv`, `node_modules`, caches and `.env` are not committed | Rebuilt by `make install`; repo goes public in Phase 7 |
