import asyncio
from typing import List

from fastapi import APIRouter, Depends, Query, WebSocket, WebSocketDisconnect
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from app.core.deps import get_current_user, get_db
from app.core.events import broadcaster
from app.db.models import ActivityLog, User
from app.schemas.admin import ActivityOut

router = APIRouter(tags=["Activity"])


@router.get("/activity", response_model=List[ActivityOut])
def list_activity(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=15, ge=1, le=50),
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    return (
        db.query(ActivityLog)
        .order_by(ActivityLog.created_at.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
        .all()
    )


@router.get("/events/activity")
async def activity_sse():
    queue = broadcaster.subscribe()

    async def event_generator():
        try:
            yield "event: connected\ndata: {\"status\": \"connected\"}\n\n"
            while True:
                try:
                    msg = await asyncio.wait_for(queue.get(), timeout=20.0)
                    yield broadcaster.format_sse(msg)
                except asyncio.TimeoutError:
                    yield ": keep-alive\n\n"
        finally:
            broadcaster.unsubscribe(queue)

    return StreamingResponse(event_generator(), media_type="text/event-stream")


@router.websocket("/ws/activity")
async def activity_websocket(websocket: WebSocket):
    await websocket.accept()
    queue = broadcaster.subscribe()
    try:
        await websocket.send_json({"event": "connected", "data": {"status": "connected"}})
        while True:
            try:
                msg = await asyncio.wait_for(queue.get(), timeout=25.0)
                await websocket.send_json(msg)
            except asyncio.TimeoutError:
                await websocket.send_json({"event": "ping"})
    except WebSocketDisconnect:
        pass
    finally:
        broadcaster.unsubscribe(queue)
