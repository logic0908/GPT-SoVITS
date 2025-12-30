from __future__ import annotations

import uuid
from pathlib import Path
from typing import Any

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse

from backend.processing import convert_with_style, separate_vocals
from backend.storage import TaskState, TaskStore

BASE_DIR = Path(__file__).resolve().parent
UPLOAD_DIR = BASE_DIR / "data" / "uploads"
OUTPUT_DIR = BASE_DIR / "data" / "outputs"

UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

app = FastAPI(title="Text Prompt Singing Style Converter")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

store = TaskStore()


@app.post("/api/upload")
async def upload_audio(file: UploadFile = File(...)) -> dict[str, Any]:
    if not file.filename:
        raise HTTPException(status_code=400, detail="Missing filename")

    task_id = str(uuid.uuid4())
    suffix = Path(file.filename).suffix.lower()
    if suffix not in {".wav", ".mp3", ".flac"}:
        raise HTTPException(status_code=400, detail="Unsupported audio format")

    raw_path = UPLOAD_DIR / f"{task_id}{suffix}"
    with raw_path.open("wb") as buffer:
        buffer.write(await file.read())

    store.create(task_id)
    store.update(task_id, state=TaskState.PROCESSING, message="Separating vocals")

    vocals_path = separate_vocals(raw_path, OUTPUT_DIR / f"{task_id}_vocals.wav")
    store.update(task_id, state=TaskState.READY, result_path=vocals_path)

    return {"task_id": task_id, "status": "ready", "vocals_url": f"/api/audio/{vocals_path.name}"}


@app.post("/api/convert")
async def convert_audio(
    task_id: str = Form(...),
    prompt: str = Form(...),
    strength: float = Form(0.7),
) -> dict[str, Any]:
    task = store.get(task_id)
    if not task or task.state != TaskState.READY:
        raise HTTPException(status_code=404, detail="Task not found or not ready")

    store.update(task_id, state=TaskState.PROCESSING, message="Converting style")
    output_path = convert_with_style(task.result_path, prompt, strength, OUTPUT_DIR)
    store.update(task_id, state=TaskState.DONE, result_path=output_path)

    return {"task_id": task_id, "status": "done", "output_url": f"/api/audio/{output_path.name}"}


@app.get("/api/status/{task_id}")
async def task_status(task_id: str) -> dict[str, Any]:
    task = store.get(task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    response = {"task_id": task_id, "status": task.state.value, "message": task.message}
    if task.result_path:
        response["result_url"] = f"/api/audio/{task.result_path.name}"
    return response


@app.get("/api/audio/{filename}")
async def serve_audio(filename: str) -> FileResponse:
    file_path = OUTPUT_DIR / filename
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="File not found")
    return FileResponse(file_path)


@app.get("/api/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}
