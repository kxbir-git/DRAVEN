from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.deps import get_current_user, get_db
from app.core.redis_client import redis_client
from app.db.models import Message, User
from app.schemas.admin import MessageOut

router = APIRouter(prefix="/messages", tags=["Messages"])


@router.get("", response_model=List[MessageOut])
def list_messages(
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    return db.query(Message).order_by(Message.created_at.desc()).all()


@router.patch("/{message_id}/read", response_model=MessageOut)
def mark_message_read(
    message_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    msg = db.get(Message, message_id)
    if not msg:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Message not found")
    msg.is_read = True
    db.commit()
    db.refresh(msg)
    redis_client.delete_prefix("dashboard:")
    return msg
