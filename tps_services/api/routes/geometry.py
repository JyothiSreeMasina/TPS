from fastapi import APIRouter, HTTPException, BackgroundTasks
from models.geometry import GeometryBuildRequest, GeometryResult
from services.geometry import GeometryService
import uuid

router = APIRouter(prefix="/api/v1/geometry", tags=["geometry"])

# Mock job storage
_jobs = {}
_geometry_results = {}

def process_geometry_build(job_id: str, request: GeometryBuildRequest):
    try:
        _jobs[job_id] = {"status": "running"}
        result = GeometryService.build(request)
        _geometry_results[result.geometry_id] = result
        _jobs[job_id] = {"status": "completed", "geometry_id": result.geometry_id}
    except Exception as e:
        _jobs[job_id] = {"status": "failed", "error": str(e)}

@router.post("/build")
async def build_geometry(request: GeometryBuildRequest, background_tasks: BackgroundTasks):
    """Submit geometry build job"""
    job_id = str(uuid.uuid4())
    _jobs[job_id] = {"status": "pending"}
    background_tasks.add_task(process_geometry_build, job_id, request)
    return {"job_id": job_id, "status": "pending"}

@router.get("/jobs/{job_id}")
async def get_job_status(job_id: str):
    """Poll job status"""
    job = _jobs.get(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    return job

@router.get("/{geometry_id}", response_model=GeometryResult)
async def get_geometry_result(geometry_id: str):
    """Retrieve completed geometry metadata"""
    result = _geometry_results.get(geometry_id)
    if not result:
        raise HTTPException(status_code=404, detail="Geometry result not found")
    return result
