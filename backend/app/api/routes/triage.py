from fastapi import APIRouter, BackgroundTasks, Depends, Request
from sqlalchemy.orm import Session

from app.database import get_db
from app.repositories.triage_runs import TriageRunRepository
from app.schemas import TriageJobCreate, TriageJobListResponse, TriageJobRead, TriageRunListResponse, TriageRunRequest, TriageRunResponse
from app.services.triage_service import TriageService, process_triage_job

router = APIRouter(prefix="/triage", tags=["triage"])


@router.post("/run", response_model=TriageRunResponse)
def run_triage(payload: TriageRunRequest, db: Session = Depends(get_db)):
    tickets, run = TriageService(db).run(payload.ticket_ids, payload.limit)
    return TriageRunResponse(processed=len(tickets), failed=run.failed_count, run=run, tickets=tickets)


@router.get("/runs", response_model=TriageRunListResponse)
def list_triage_runs(limit: int = 10, db: Session = Depends(get_db)):
    return TriageRunListResponse(items=TriageRunRepository(db).list_recent(limit=limit))


@router.post("/jobs", response_model=TriageJobRead, status_code=202)
def create_triage_job(
    payload: TriageJobCreate,
    background_tasks: BackgroundTasks,
    request: Request,
    db: Session = Depends(get_db),
):
    job = TriageService(db).create_job(payload.ticket_ids, payload.limit)
    if getattr(request.app.state, "run_background_jobs", True):
        background_tasks.add_task(process_triage_job, job.job_id)
    return TriageService(db).get_job(job.job_id)


@router.get("/jobs", response_model=TriageJobListResponse)
def list_triage_jobs(limit: int = 8, db: Session = Depends(get_db)):
    return TriageJobListResponse(items=TriageService(db).list_jobs(limit=limit))


@router.get("/jobs/{job_id}", response_model=TriageJobRead)
def get_triage_job(job_id: str, db: Session = Depends(get_db)):
    return TriageService(db).get_job(job_id)


@router.post("/jobs/{job_id}/cancel", response_model=TriageJobRead)
def cancel_triage_job(job_id: str, db: Session = Depends(get_db)):
    job = TriageService(db).cancel_job(job_id)
    return TriageService(db).get_job(job.job_id)


@router.post("/jobs/{job_id}/retry-failed", response_model=TriageJobRead, status_code=202)
def retry_failed_triage_job(
    job_id: str,
    background_tasks: BackgroundTasks,
    request: Request,
    db: Session = Depends(get_db),
):
    job = TriageService(db).create_retry_failed_job(job_id)
    if getattr(request.app.state, "run_background_jobs", True):
        background_tasks.add_task(process_triage_job, job.job_id)
    return TriageService(db).get_job(job.job_id)
