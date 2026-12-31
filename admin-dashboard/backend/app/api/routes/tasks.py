from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.deps import get_current_user, get_db, record_audit, require_roles
from app.core.events import broadcaster
from app.db.models import Task, User
from app.schemas.admin import TaskCreate, TaskOut, TaskUpdate

router = APIRouter(prefix="/tasks", tags=["Tasks"])


@router.get("", response_model=List[TaskOut])
def list_tasks(
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    return db.query(Task).order_by(Task.id.asc()).all()


@router.post("", response_model=TaskOut, status_code=status.HTTP_201_CREATED)
def create_task(
    payload: TaskCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("Admin", "Manager")),
):
    task = Task(**payload.model_dump())
    if task.progress >= 100:
        task.status = "Completed"
    db.add(task)
    db.flush()
    record_audit(db, current_user, "CREATE_TASK", f"task:{task.id}", task.title)
    db.commit()
    db.refresh(task)
    broadcaster.publish_sync("task_updated", {"task_id": task.id, "title": task.title, "progress": task.progress})
    return task


@router.patch("/{task_id}", response_model=TaskOut)
def update_task(
    task_id: int,
    payload: TaskUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("Admin", "Manager")),
):
    task = db.get(Task, task_id)
    if not task:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")

    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(task, field, value)

    if task.progress >= 100:
        task.status = "Completed"
    elif task.progress > 0 and task.status == "Pending":
        task.status = "In Progress"

    record_audit(db, current_user, "UPDATE_TASK", f"task:{task.id}", f"progress={task.progress}%")
    db.commit()
    db.refresh(task)
    broadcaster.publish_sync("task_updated", {"task_id": task.id, "title": task.title, "progress": task.progress})
    return task


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(
    task_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("Admin", "Manager")),
):
    task = db.get(Task, task_id)
    if not task:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    record_audit(db, current_user, "DELETE_TASK", f"task:{task.id}", task.title)
    db.delete(task)
    db.commit()
