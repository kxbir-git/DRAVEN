from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.deps import get_current_user, get_db, record_audit, require_roles
from app.db.models import ScheduleEvent, User
from app.schemas.admin import ScheduleCreate, ScheduleOut, ScheduleUpdate

router = APIRouter(prefix="/schedule", tags=["Schedule"])


@router.get("", response_model=List[ScheduleOut])
def list_schedule(
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    return db.query(ScheduleEvent).order_by(ScheduleEvent.start_time.asc()).all()


@router.post("", response_model=ScheduleOut, status_code=status.HTTP_201_CREATED)
def create_schedule_event(
    payload: ScheduleCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("Admin", "Manager")),
):
    event = ScheduleEvent(**payload.model_dump())
    db.add(event)
    db.flush()
    record_audit(db, current_user, "CREATE_SCHEDULE", f"schedule:{event.id}", event.title)
    db.commit()
    db.refresh(event)
    return event


@router.patch("/{event_id}", response_model=ScheduleOut)
def update_schedule_event(
    event_id: int,
    payload: ScheduleUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("Admin", "Manager")),
):
    event = db.get(ScheduleEvent, event_id)
    if not event:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Schedule event not found")
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(event, field, value)
    record_audit(db, current_user, "UPDATE_SCHEDULE", f"schedule:{event.id}", event.title)
    db.commit()
    db.refresh(event)
    return event


@router.delete("/{event_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_schedule_event(
    event_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("Admin", "Manager")),
):
    event = db.get(ScheduleEvent, event_id)
    if not event:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Schedule event not found")
    record_audit(db, current_user, "DELETE_SCHEDULE", f"schedule:{event.id}", event.title)
    db.delete(event)
    db.commit()
