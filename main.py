import os
import uuid
import shutil
import logging
from typing import List, Optional
from fastapi import FastAPI, UploadFile, File, Form, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from redis import Redis
from rq import Queue

from database import get_db, Job
import worker

# Setup Logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="Asynchronous Document Processing API")

@app.get("/", response_model=dict)
def read_root():
    """
    Welcome endpoint with basic API info.
    """
    return {
        "message": "Welcome to the Asynchronous Document Processing API",
        "status": "online",
        "documentation": "/docs",
        "endpoints": {
            "submit_job": "POST /jobs",
            "get_job_status": "GET /jobs/{job_id}",
            "list_jobs": "GET /jobs"
        }
    }

# Setup Redis and RQ
REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379")
redis_conn = None
job_queue = None

try:
    redis_conn = Redis.from_url(REDIS_URL, socket_connect_timeout=1)
    redis_conn.ping() # Check connection
    job_queue = Queue("doc_processing", connection=redis_conn)
    logger.info("Connected to Redis. Using RQ for background processing.")
except Exception as e:
    logger.warning(f"Could not connect to Redis at {REDIS_URL}. Falling back to FastAPI BackgroundTasks. Error: {e}")

# Storage for uploaded files
UPLOAD_DIR = "storage"
os.makedirs(UPLOAD_DIR, exist_ok=True)

@app.post("/jobs", response_model=dict, status_code=201)
async def create_job(
    background_tasks: BackgroundTasks,
    file: Optional[UploadFile] = File(None),
    file_url: Optional[str] = Form(None),
    db: Session = Depends(get_db)
):
    """
    Submit a document for processing (either via file upload or URL).
    """
    if not file and not file_url:
        raise HTTPException(status_code=400, detail="Either file or file_url must be provided.")

    job_id = str(uuid.uuid4())
    filename = "unknown"

    if file:
        filename = file.filename
        file_path = os.path.join(UPLOAD_DIR, f"{job_id}_{filename}")
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        source = file_path
    else:
        filename = file_url.split("/")[-1] or "remote_file"
        source = file_url

    # Create job record in DB
    new_job = Job(id=job_id, filename=filename, status="queued")
    db.add(new_job)
    db.commit()
    db.refresh(new_job)

    # Enqueue background task
    if job_queue:
        job_queue.enqueue(worker.process_document, job_id, source)
        logger.info(f"Job {job_id} enqueued via Redis/RQ.")
    else:
        background_tasks.add_task(worker.process_document, job_id, source)
        logger.info(f"Job {job_id} added via FastAPI BackgroundTasks.")
    
    return {
        "job_id": job_id,
        "status": new_job.status,
        "filename": filename,
        "created_at": new_job.created_at
    }

@app.get("/jobs/{job_id}", response_model=dict)
def get_job_status(job_id: str, db: Session = Depends(get_db)):
    """
    Fetch job status and results.
    """
    job = db.query(Job).filter(Job.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")

    return {
        "job_id": job.id,
        "filename": job.filename,
        "status": job.status,
        "created_at": job.created_at,
        "updated_at": job.updated_at,
        "completed_at": job.completed_at,
        "result": job.result,
        "error": job.error
    }

@app.get("/jobs", response_model=List[dict])
def list_jobs(db: Session = Depends(get_db)):
    """
    List all document processing jobs.
    """
    jobs = db.query(Job).order_by(Job.created_at.desc()).all()
    return [
        {
            "job_id": job.id,
            "filename": job.filename,
            "status": job.status,
            "created_at": job.created_at
        } for job in jobs
    ]

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
