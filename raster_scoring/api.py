from celery.result import AsyncResult
from fastapi import FastAPI
from pydantic import BaseModel

from raster_scoring.tasks import app as celery_app
from raster_scoring.tasks import sample_raster

app = FastAPI(
    root_path="/api",
)


class Point(BaseModel):
    id: int
    lat: float
    lon: float


class SampleRequest(BaseModel):
    points: list[Point]


class JobResponse(BaseModel):
    job_id: str
    status: str
    results: list[dict] | None = None
    error: str | None = None


_STATUS_MAP = {
    "PENDING": "pending",
    "STARTED": "running",
    "RETRY": "running",
    "SUCCESS": "completed",
    "FAILURE": "failed",
    "REVOKED": "cancelled",
}


@app.get("/healthz")
def health_check():
    return {"status": "ok"}


@app.post("/jobs", response_model=JobResponse, status_code=202)
def create_job(request: SampleRequest):
    points_data = [p.model_dump() for p in request.points]
    result = sample_raster.delay(points_data)  # type: ignore[attr-defined]

    return JobResponse(job_id=result.id, status="pending")


@app.get("/jobs/{job_id}", response_model=JobResponse)
def get_job(job_id: str):
    result = AsyncResult(job_id, app=celery_app)
    status: str = _STATUS_MAP.get(result.state) or result.state.lower()

    if result.state == "SUCCESS":
        return JobResponse(job_id=job_id, status=status, results=result.result)

    if result.state == "FAILURE":
        return JobResponse(job_id=job_id, status=status, error=str(result.result))

    return JobResponse(job_id=job_id, status=status)
