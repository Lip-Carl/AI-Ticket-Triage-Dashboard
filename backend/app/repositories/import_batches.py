from uuid import uuid4

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import ImportBatch


class ImportBatchRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_by_key(self, idempotency_key: str | None) -> ImportBatch | None:
        if not idempotency_key:
            return None
        return self.db.execute(
            select(ImportBatch).where(ImportBatch.idempotency_key == idempotency_key)
        ).scalars().first()

    def create(
        self,
        *,
        filename: str,
        idempotency_key: str | None,
        dry_run: bool,
        total_rows: int,
        valid_rows: int,
        imported_count: int,
        skipped_count: int,
        error_count: int,
    ) -> ImportBatch:
        batch = ImportBatch(
            batch_id=f"IMP-{uuid4().hex[:12].upper()}",
            idempotency_key=idempotency_key,
            filename=filename,
            dry_run=dry_run,
            total_rows=total_rows,
            valid_rows=valid_rows,
            imported_count=imported_count,
            skipped_count=skipped_count,
            error_count=error_count,
        )
        self.db.add(batch)
        self.db.commit()
        self.db.refresh(batch)
        return batch
