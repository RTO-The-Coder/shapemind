from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from shapemind.config import settings

app = FastAPI(title="ShapeMind")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins.split(","),
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
def health() -> dict[str, str]:
    return {"status": "ok", "model": settings.llm_model}
