from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas import AnalyticsResponse, ObservabilityResponse
from app.services.analytics_service import AnalyticsService
from app.services.observability_service import ObservabilityService

router = APIRouter(prefix="/analytics", tags=["analytics"])


@router.get("", response_model=AnalyticsResponse)
def analytics(db: Session = Depends(get_db)):
    return AnalyticsService(db).get_dashboard()


@router.get("/observability", response_model=ObservabilityResponse)
def observability(db: Session = Depends(get_db)):
    return ObservabilityService(db).get()
