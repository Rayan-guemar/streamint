import json
import time

import redis.asyncio as aioredis
from channels.db import database_sync_to_async
from channels.generic.websocket import AsyncWebsocketConsumer
from django.conf import settings

from .models import StreamSession

redis_client = aioredis.Redis.from_url(settings.REDIS_URL, decode_responses=True)


class RoomConsumer(AsyncWebsocketConsumer):
    @database_sync_to_async
    def _is_session_host(self) -> bool:
        user = self.scope.get("user")
        if not user or not user.is_authenticated:
            return False
        return StreamSession.objects.filter(code=self.code, host=user).exists()

    async def _send_current_state(self):
        raw_state = await redis_client.get(self.state_key)
        if not raw_state:
            return
        state = json.loads(raw_state)
        current_time = state.get("time", 0.0)
        is_playing = state.get("is_playing", False)
        if is_playing and "updated_at" in state:
            current_time += time.time() - state["updated_at"]
        await self.send(
            text_data=json.dumps(
                {
                    "type": "initial_sync",
                    "time": current_time,
                    "is_playing": is_playing,
                }
            )
        )

    async def connect(self):
        self.code = self.scope["url_route"]["kwargs"]["code"]
        self.group_name = f"room_{self.code}"
        self.state_key = f"room_state:{self.code}"
        self.participants_key = f"room_participants:{self.code}"
        self.is_host = await self._is_session_host()

        await self.channel_layer.group_add(self.group_name, self.channel_name)
        await self.accept()
        await redis_client.sadd(self.participants_key, self.channel_name)
        await self._notify_participants_changed()
        await self._send_current_state()

    async def disconnect(self, code):
        await self.channel_layer.group_discard(self.group_name, self.channel_name)
        await redis_client.srem(self.participants_key, self.channel_name)
        await self._notify_participants_changed()

    async def _notify_participants_changed(self):
        await self.channel_layer.group_send(
            self.group_name,
            {"type": "room.participants_changed"},
        )

    async def room_participants_changed(self, event):
        count = await redis_client.scard(self.participants_key)
        await self.send(text_data=json.dumps({
            "type": "participant_count",
            "count": count,
        }))

    async def receive(self, text_data):
        data = json.loads(text_data)
        event_type = data.get("type")

        if event_type == "participant_count":
            return

        if event_type == "request_sync":
            await self._send_current_state()
            return

        if event_type in ("play", "pause", "seek", "sync"):
            if not self.is_host:
                return
            raw_state = await redis_client.get(self.state_key)

            if raw_state:
                state = json.loads(raw_state)
            else:
                state = {
                    "time": 0.0,
                    "is_playing": False,
                    "updated_at": time.time(),
                }

            if "time" in data:
                state["time"] = float(data["time"])
            elif state.get("is_playing") and "updated_at" in state:
                state["time"] += time.time() - state["updated_at"]

            if event_type in ("play", "sync"):
                state["is_playing"] = True
            elif event_type == "pause":
                state["is_playing"] = False

            state["updated_at"] = time.time()
            await redis_client.set(self.state_key, json.dumps(state), ex=86400)

        await self.channel_layer.group_send(self.group_name, {"type": "room.message", "data": data})

    async def room_message(self, event):
        await self.send(text_data=json.dumps(event["data"]))
