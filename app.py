"""Small FastAPI layer for the no-build web demo."""

from pathlib import Path
from typing import Literal

from fastapi import FastAPI
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from _client import is_offline
from models import StorySpec
from orchestrator import revise_from_feedback, run_pipeline

app = FastAPI(title="storyTime", description="A safety-first bedtime story generator")

_FRONTEND_DIR = Path(__file__).parent / "frontend"


class StoryRequest(BaseModel):
    request: str = ""
    length: Literal["short", "medium", "long"] = "medium"


class FeedbackRequest(BaseModel):
    story: str
    spec: StorySpec
    feedback: str


@app.get("/api/health")
def health() -> dict:
    return {"status": "ok", "mode": "offline" if is_offline() else "live"}


@app.post("/api/story")
def story(req: StoryRequest) -> JSONResponse:
    result = run_pipeline(req.request, length_hint=req.length)
    return JSONResponse(result.model_dump(mode="json"))


@app.post("/api/revise")
def revise(req: FeedbackRequest) -> JSONResponse:
    result = revise_from_feedback(req.story, req.spec, req.feedback)
    return JSONResponse(result.model_dump(mode="json"))


# Mounted last so the /api routes above take precedence. html=True serves
# frontend/index.html at "/".
app.mount("/", StaticFiles(directory=_FRONTEND_DIR, html=True), name="frontend")
