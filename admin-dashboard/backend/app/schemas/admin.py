from datetime import datetime
from typing import Optional
from pydantic import BaseModel, EmailStr, Field


class ActivityOut(BaseModel):
    id: int
    type: str
    message: str
    created_at: datetime

    model_config = {"from_attributes": True}


class TaskCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    progress: int = Field(default=0, ge=0, le=100)
    status: str = Field(default="In Progress")


class TaskUpdate(BaseModel):
    title: Optional[str] = Field(default=None, min_length=1, max_length=200)
    progress: Optional[int] = Field(default=None, ge=0, le=100)
    status: Optional[str] = None


class TaskOut(BaseModel):
    id: int
    title: str
    progress: int
    status: str

    model_config = {"from_attributes": True}


class ScheduleCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=160)
    start_time: datetime
    end_time: datetime
    color: str = "#3B82F6"
    category: str = "Meeting"


class ScheduleUpdate(BaseModel):
    title: Optional[str] = Field(default=None, min_length=1, max_length=160)
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    color: Optional[str] = None
    category: Optional[str] = None


class ScheduleOut(BaseModel):
    id: int
    title: str
    start_time: datetime
    end_time: datetime
    color: str
    category: str

    model_config = {"from_attributes": True}


class MessageOut(BaseModel):
    id: int
    sender_name: str
    sender_email: str
    subject: str
    body: str
    is_read: bool
    created_at: datetime

    model_config = {"from_attributes": True}


class StoreSettingOut(BaseModel):
    id: int
    store_name: str
    support_email: str
    currency: str
    timezone: str
    maintenance_mode: bool
    email_notifications: bool

    model_config = {"from_attributes": True}


class StoreSettingUpdate(BaseModel):
    store_name: Optional[str] = None
    support_email: Optional[EmailStr] = None
    currency: Optional[str] = None
    timezone: Optional[str] = None
    maintenance_mode: Optional[bool] = None
    email_notifications: Optional[bool] = None


class UserCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=120)
    email: EmailStr
    password: str = Field(..., min_length=6)
    role: str = Field(default="Support")


class UserUpdate(BaseModel):
    name: Optional[str] = Field(default=None, min_length=1, max_length=120)
    role: Optional[str] = None
    is_active: Optional[bool] = None


class AuditLogOut(BaseModel):
    id: int
    actor_email: str
    action: str
    target: str
    details: Optional[str]
    created_at: datetime

    model_config = {"from_attributes": True}
