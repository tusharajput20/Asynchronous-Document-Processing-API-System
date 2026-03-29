# Asynchronous Document Processing API System

This project is a backend system for asynchronous document processing. It allows users to submit document files or URLs, which are then processed in the background by a worker queue. Users can track the status of their jobs and retrieve results via APIs.

## Architecture Overview

- **FastAPI**: Provides the web API for job submission and status tracking.
- **SQLite**: Persists job information, status, and results.
- **Redis (Optional)**: Acts as a message broker for the task queue.
- **RQ (Redis Queue) (Optional)**: Manages background task execution with workers.
- **FastAPI BackgroundTasks (Fallback)**: If Redis is not available (e.g., running locally on Windows without Docker), the system automatically falls back to using FastAPI's built-in `BackgroundTasks` to process jobs asynchronously within the same process.
- **Docker**: Containerizes the entire system for easy deployment.

### Functional Features
1. **Job Submission API**: Accepts a document file or URL.
2. **Background Processing**: Jobs are processed asynchronously with a simulated 10-20s delay.
3. **Job Status API**: Fetch status (queued, processing, completed, failed) and mock results.
4. **Job Listing API**: List all submitted jobs and their current status.
5. **Job Persistence**: All job data is saved in a SQLite database.
6. **Error Handling**: Basic retry and failure management for background tasks.
7. **Concurrency**: Supports multiple concurrent processing jobs through multiple workers.

## Project Structure
```text
.
├── main.py             # FastAPI application and endpoints
├── database.py         # SQLAlchemy models and DB configuration
├── worker.py           # Background processing logic
├── requirements.txt    # Python dependencies
├── Dockerfile          # App container configuration
├── docker-compose.yml  # Multi-container setup
├── storage/            # Local directory for uploaded files
└── jobs.db             # SQLite database file (created automatically)
```

## Setup Instructions

### Prerequisites
- Docker and Docker Compose (Recommended)
- OR Python 3.9+ and Redis (Local installation)

### Method 1: Running with Docker Compose (Recommended)

1.  Clone the repository and navigate to the project folder.
2.  Run the following command to start the entire system:
    ```bash
    docker-compose up --build
    ```
3.  The API will be available at `http://localhost:8000`.
4.  The interactive API documentation (Swagger UI) can be accessed at `http://localhost:8000/docs`.

### Method 2: Local Setup (Manual)

1.  **Install dependencies**:
    ```bash
    pip install -r requirements.txt
    ```
2.  **Start Redis server**: Ensure you have Redis installed and running locally.
3.  **Run the FastAPI app**:
    ```bash
    uvicorn main:app --reload
    ```
4.  **Start the background worker** (in a separate terminal):
    ```bash
    rq worker doc_processing
    ```

## API Documentation

### 1. Submit a Job
- **Endpoint**: `POST /jobs`
- **Description**: Submit a document file or a file URL.
- **Parameters**:
  - `file`: (Optional) Multipart form-data file.
  - `file_url`: (Optional) URL of the file to be processed.
- **Response**: Returns the `job_id`, `status`, and `created_at` timestamp.

### 2. Get Job Status
- **Endpoint**: `GET /jobs/{job_id}`
- **Description**: Retrieve current status and results for a specific job.
- **Response**: Includes status, timestamps, and `result` (if completed).

### 3. List All Jobs
- **Endpoint**: `GET /jobs`
- **Description**: List all jobs submitted to the system.

## Simulated Processing Logic
The worker simulates document processing with:
- A random delay of **10 to 20 seconds**.
- A **90% success rate** to demonstrate error handling for failures.
- Mock result extraction including document metadata (type, word count, summary).
