from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.deps import get_current_user, get_db, record_audit, require_roles
from app.db.models import StoreSetting, User
from app.schemas.admin import StoreSettingOut, StoreSettingUpdate

router = APIRouter(prefix="/settings", tags=["Settings"])


@router.get("", response_model=StoreSettingOut)
def get_settings(
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    setting = db.query(StoreSetting).first()
    if not setting:
        setting = StoreSetting()
        db.add(setting)
        db.commit()
        db.refresh(setting)
    return setting


@router.patch("", response_model=StoreSettingOut)
def update_settings(
    payload: StoreSettingUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("Admin")),
):
    setting = db.query(StoreSetting).first()
    if not setting:
        setting = StoreSetting()
        db.add(setting)
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(setting, field, value)
    record_audit(db, current_user, "UPDATE_SETTINGS", "store_settings", "Updated store configuration")
    db.commit()
    db.refresh(setting)
    return setting
