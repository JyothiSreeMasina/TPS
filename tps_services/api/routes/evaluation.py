from fastapi import APIRouter, HTTPException, BackgroundTasks
from models.evaluation import EvaluationRunRequest, EvaluationResult
from services.evaluation import EvaluationService
import uuid

router = APIRouter(prefix="/api/v1/evaluate", tags=["evaluation"])

_jobs = {}
_evaluation_results = {}

def process_evaluation_run(job_id: str, request: EvaluationRunRequest):
    try:
        _jobs[job_id] = {"status": "running"}
        result = EvaluationService.run(request)
        _evaluation_results[result.evaluation_id] = result
        _jobs[job_id] = {"status": "completed", "evaluation_id": result.evaluation_id}
    except Exception as e:
        _jobs[job_id] = {"status": "failed", "error": str(e)}

@router.post("/run")
async def build_evaluation(request: EvaluationRunRequest, background_tasks: BackgroundTasks):
    job_id = str(uuid.uuid4())
    _jobs[job_id] = {"status": "pending"}
    background_tasks.add_task(process_evaluation_run, job_id, request)
    return {"job_id": job_id, "status": "pending"}

@router.get("/jobs/{job_id}")
async def get_job_status(job_id: str):
    job = _jobs.get(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    return job

@router.get("/{eval_id}", response_model=EvaluationResult)
async def get_evaluation_result(eval_id: str):
    result = _evaluation_results.get(eval_id)
    if not result:
        raise HTTPException(status_code=404, detail="Evaluation result not found")
    return result

@router.get("/{eval_id}/dvh")
async def get_evaluation_dvh(eval_id: str):
    result = _evaluation_results.get(eval_id)
    if not result:
        raise HTTPException(status_code=404, detail="Evaluation result not found")
    return result.dvh_curves
