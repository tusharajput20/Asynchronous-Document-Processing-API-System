import time
import random
import logging
from datetime import datetime
from database import SessionLocal, Job

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def process_document(job_id: str, source: str):
    """
    Simulates document processing.
    Updates the database with status and results.
    """
    db = SessionLocal()
    try:
        # 1. Update status to 'processing'
        job = db.query(Job).filter(Job.id == job_id).first()
        if not job:
            logger.error(f"Job {job_id} not found in database.")
            return

        job.status = "processing"
        db.commit()
        logger.info(f"Job {job_id} is now processing...")

        # 2. Simulate processing delay (10-20 seconds)
        processing_time = random.randint(10, 20)
        time.sleep(processing_time)

        # 3. Simulate success or failure
        # 90% chance of success, 10% chance of failure for simulation
        if random.random() < 0.1:
            raise Exception("Random processing error occurred.")

        # 4. Generate mock JSON result
        mock_result = {
            "document_type": "PDF" if source.endswith(".pdf") else "Unknown",
            "page_count": random.randint(1, 100),
            "word_count": random.randint(500, 5000),
            "language": "English",
            "extracted_data": {
                "author": "Mock Author",
                "summary": "This is a simulated summary of the document content.",
                "keywords": ["asynchronous", "processing", "API", "worker"]
            },
            "processing_duration_seconds": processing_time
        }

        # 5. Update status to 'completed'
        job.status = "completed"
        job.completed_at = datetime.utcnow()
        job.result = mock_result
        db.commit()
        logger.info(f"Job {job_id} completed successfully.")

    except Exception as e:
        logger.error(f"Error processing job {job_id}: {str(e)}")
        # 6. Update status to 'failed'
        job.status = "failed"
        job.error = str(e)
        db.commit()
    finally:
        db.close()

if __name__ == "__main__":
    # This is for manual testing or if we want to run a simple worker script
    # For RQ, we usually run `rq worker` in the terminal.
    pass
