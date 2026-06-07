from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.auth import DemoRole, require_role
from app.database import get_db
from app.repositories.prompts import PromptRepository
from app.schemas import PromptConfigRead, PromptConfigUpdate, PromptExperimentCreate, PromptExperimentRead
from app.services.prompt_experiment_service import PromptExperimentService

router = APIRouter(prefix="/prompt-config", tags=["prompt-config"])


@router.get("", response_model=PromptConfigRead)
def get_prompt_config(db: Session = Depends(get_db)):
    return PromptRepository(db).ensure_default()


@router.put("", response_model=PromptConfigRead)
def update_prompt_config(
    payload: PromptConfigUpdate,
    db: Session = Depends(get_db),
    role=Depends(require_role(DemoRole.ADMIN)),
):
    return PromptRepository(db).activate(payload.version, payload.template)


@router.post("/experiments", response_model=PromptExperimentRead)
def create_prompt_experiment(
    payload: PromptExperimentCreate,
    db: Session = Depends(get_db),
    role=Depends(require_role(DemoRole.ADMIN)),
):
    return PromptExperimentService(db).create(payload)


@router.get("/experiments", response_model=list[PromptExperimentRead])
def list_prompt_experiments(db: Session = Depends(get_db)):
    return PromptExperimentService(db).list_recent()
