import asyncio
import json
from datetime import datetime, timezone
from typing import Any, Dict, Set


class ActivityBroadcaster:
    """In-memory pub/sub broadcaster for real-time WebSocket and SSE activity updates."""

    def __init__(self) -> None:
        self._subscribers: Set[asyncio.Queue] = set()

    def subscribe(self) -> asyncio.Queue:
        queue: asyncio.Queue = asyncio.Queue(maxsize=100)
        self._subscribers.add(queue)
        return queue

    def unsubscribe(self, queue: asyncio.Queue) -> None:
        self._subscribers.discard(queue)

    async def publish(self, event_type: str, payload: Dict[str, Any]) -> None:
        message = {
            "event": event_type,
            "data": payload,
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }
        dead: list[asyncio.Queue] = []
        for queue in self._subscribers:
            try:
                queue.put_nowait(message)
            except asyncio.QueueFull:
                dead.append(queue)
        for q in dead:
            self._subscribers.discard(q)

    def publish_sync(self, event_type: str, payload: Dict[str, Any]) -> None:
        try:
            loop = asyncio.get_running_loop()
            loop.create_task(self.publish(event_type, payload))
        except RuntimeError:
            pass

    @staticmethod
    def format_sse(message: Dict[str, Any]) -> str:
        return f"event: {message['event']}\ndata: {json.dumps(message, default=str)}\n\n"


broadcaster = ActivityBroadcaster()
