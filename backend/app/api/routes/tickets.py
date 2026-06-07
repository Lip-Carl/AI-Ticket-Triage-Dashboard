from fastapi import APIRouter, Depends, File, Query, UploadFile, status
from sqlalchemy.orm import Session

from app.auth import DemoRole, require_role
from app.database import get_db
from app.models import AssignedTeam, Category, Priority, TicketStatus
from app.schemas import ImportResult, ReviewAuditLogRead, TicketCreate, TicketListResponse, TicketRead, TicketReviewUpdate
from app.services.ticket_service import TicketService

router = APIRouter(prefix="/tickets", tags=["tickets"])


@router.post("", response_model=TicketRead, status_code=status.HTTP_201_CREATED)
def create_ticket(payload: TicketCreate, db: Session = Depends(get_db)):
    return TicketService(db).create_ticket(payload)


@router.get("", response_model=TicketListResponse)
def list_tickets(
    category: Category | None = None,
    priority: Priority | None = None,
    status_filter: TicketStatus | None = Query(default=None, alias="status"),
    assigned_team: AssignedTeam | None = None,
    search: str | None = Query(default=None, max_length=120),
    sort_by: str = Query(default="created_at", pattern="^(created_at|priority|confidence_score|status|category|assigned_team)$"),
    sort_dir: str = Query(default="desc", pattern="^(asc|desc)$"),
    limit: int = Query(default=100, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
):
    items, total = TicketService(db).list_tickets(
        category=category.value if category else None,
        priority=priority.value if priority else None,
        status=status_filter.value if status_filter else None,
        assigned_team=assigned_team.value if assigned_team else None,
        search=search,
        sort_by=sort_by,
        sort_dir=sort_dir,
        limit=limit,
        offset=offset,
    )
    return TicketListResponse(items=items, total=total, limit=limit, offset=offset)


@router.patch("/{ticket_id}/review", response_model=TicketRead)
def update_review(
    ticket_id: str,
    payload: TicketReviewUpdate,
    db: Session = Depends(get_db),
    role=Depends(require_role(DemoRole.REVIEWER)),
):
    if payload.status == TicketStatus.ESCALATED and role == DemoRole.REVIEWER:
        from fastapi import HTTPException

        raise HTTPException(status_code=403, detail="Manager role required to escalate tickets")
    return TicketService(db).update_review(ticket_id, payload)


@router.get("/{ticket_id}/audit-logs", response_model=list[ReviewAuditLogRead])
def list_audit_logs(ticket_id: str, db: Session = Depends(get_db)):
    return TicketService(db).list_audit_logs(ticket_id)


@router.post("/import", response_model=ImportResult)
async def import_tickets(
    file: UploadFile = File(...),
    dry_run: bool = Query(default=False),
    idempotency_key: str | None = Query(default=None, max_length=120),
    db: Session = Depends(get_db),
):
    return await TicketService(db).import_csv(file, dry_run=dry_run, idempotency_key=idempotency_key)
