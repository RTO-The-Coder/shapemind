PY = .venv\Scripts\python.exe

.PHONY: install dev backend frontend test

install:
	cd backend && py -3.12 -m venv .venv && $(PY) -m pip install -e ".[dev]"
	cd frontend && npm install

dev:
	$(MAKE) -j2 backend frontend

backend:
	cd backend && $(PY) -m uvicorn shapemind.main:app --reload --port 8000

frontend:
	cd frontend && npm run dev

test:
	cd backend && $(PY) -m ruff check . && $(PY) -m pytest -q
	cd frontend && npm run lint
