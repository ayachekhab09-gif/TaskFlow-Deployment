import json
import logging
import time
from datetime import datetime, timezone
from typing import Dict, List, Optional

from fastapi import FastAPI, HTTPException, Request, Response
from pydantic import BaseModel
from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST

# 1. إعداد JSON Logging
class JSONFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        log_record = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "level": record.levelname,
            "message": record.getMessage(),
            "logger": record.name,
        }
        return json.dumps(log_record)

handler = logging.StreamHandler()
handler.setFormatter(JSONFormatter())
logger = logging.getLogger("taskflow")
logger.setLevel(logging.INFO)
logger.handlers = [handler]

# 2. تعريف FastAPI App
app = FastAPI(title="TaskFlow API", version="1.0.0")

# 3. تعريف Prometheus Metrics
REQUEST_COUNT = Counter(
    "http_requests_total",
    "Total HTTP requests",
    ["method", "endpoint", "status_code"],
)
REQUEST_LATENCY = Histogram(
    "http_request_duration_seconds",
    "HTTP request latency in seconds",
    ["method", "endpoint"],
)

@app.middleware("http")
async def monitor_requests(request: Request, call_next):
    start_time = time.time()
    response = await call_next(request)
    duration = time.time() - start_time

    endpoint = request.url.path
    if endpoint != "/metrics":
        REQUEST_COUNT.labels(
            method=request.method,
            endpoint=endpoint,
            status_code=str(response.status_code),
        ).inc()
        REQUEST_LATENCY.labels(
            method=request.method,
            endpoint=endpoint,
        ).observe(duration)
        logger.info(
            f"{request.method} {endpoint} status={response.status_code} duration={duration:.4f}s"
        )

    return response

# 4. نماذج البيانات والتخزين المؤقت في الذاكرة (In-Memory Storage)
class TaskCreate(BaseModel):
    title: str
    description: Optional[str] = None
    completed: bool = False

class Task(TaskCreate):
    id: int

tasks_db: Dict[int, Task] = {
    1: Task(id=1, title="Setup FastAPI", description="Create core API", completed=True),
    2: Task(id=2, title="Configure Docker", description="Write Dockerfile and Compose", completed=False),
}
next_id = 3

# 5. نقاط النهاية (Endpoints)
@app.get("/health")
def health_check():
    return {"status": "healthy", "service": "TaskFlow API"}

@app.get("/metrics")
def metrics():
    return Response(content=generate_latest(), media_type=CONTENT_TYPE_LATEST)

@app.get("/tasks", response_model=List[Task])
def list_tasks():
    return list(tasks_db.values())

@app.post("/tasks", response_model=Task, status_code=201)
def create_task(task: TaskCreate):
    global next_id
    new_task = Task(id=next_id, **task.model_dump())
    tasks_db[next_id] = new_task
    next_id += 1
    logger.info(f"Created task id={new_task.id} title='{new_task.title}'")
    return new_task

@app.get("/tasks/{task_id}", response_model=Task)
def get_task(task_id: int):
    if task_id not in tasks_db:
        raise HTTPException(status_code=404, detail="Task not found")
    return tasks_db[task_id]

@app.delete("/tasks/{task_id}")
def delete_task(task_id: int):
    if task_id not in tasks_db:
        raise HTTPException(status_code=404, detail="Task not found")
    deleted = tasks_db.pop(task_id)
    logger.info(f"Deleted task id={task_id}")
    return {"message": f"Task '{deleted.title}' deleted successfully"}