from fastapi import FastAPI, File, UploadFile, Request, HTTPException
from fastapi.responses import JSONResponse
import os
import uuid
from celery.result import AsyncResult
from tasks import process_video_task
import shutil
from dotenv import load_dotenv
from fastapi.middleware.cors import CORSMiddleware
import secrets
load_dotenv()

API_KEY = os.getenv("API_KEY")
app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

def verify_api_key(request: Request):
    api_key = request.headers.get("x-api-key")
    if not api_key or not secrets.compare_digest(api_key, API_KEY):
        raise HTTPException(status_code=403, detail="Forbidden")

@app.post("/process")
async def process_video(request: Request, file: UploadFile = File(...)):
    verify_api_key(request)

    session_id = str(uuid.uuid4())
    os.makedirs("temp", exist_ok=True)
    input_path = f"temp/{session_id}_input.mp4"

    with open(input_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    task = process_video_task.apply_async(args=[input_path, session_id])

    return JSONResponse({"task_id": task.id, "session_id": session_id})

@app.get("/status/{task_id}")
def get_status(task_id: str):
    task_result = AsyncResult(task_id)
    state = task_result.state

    if state == "PENDING":
        progress = task_result.info.get('progress') if task_result.info else 0
        return {"status": "pending", "progress": round(progress)}
    elif state == "PROGRESS":
        progress = task_result.info.get('progress', 0)
        return {"status": "processing", "progress": round(progress)}
    elif state == "STARTED":
        progress = task_result.info.get('progress', 0)
        return {"status": "processing", "progress": round(progress)}
    elif state == "SUCCESS":
        return {
            "status": "completed",
            "result": task_result.result
        }
    elif state == "FAILURE":
        return {"status": "failed", "error": str(task_result.result)}
    else:
        return {"status": str(state)}