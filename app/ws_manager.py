# app/ws_manager.py
import json
from typing import Dict, List
from fastapi import WebSocket, WebSocketDisconnect

class ConnectionManager:
    def __init__(self):
        # store websockets by role and id
        # e.g. {"reporter": {incident_id: websocket}, "responder": {responder_id: websocket}}
        self.active: Dict[str, Dict[str, WebSocket]] = {"reporter": {}, "responder": {}}

    async def connect(self, role: str, id: str, websocket: WebSocket):
        await websocket.accept()
        self.active.setdefault(role, {})[id] = websocket

    def disconnect(self, role: str, id: str):
        roledict = self.active.get(role, {})
        ws = roledict.pop(id, None)
        return ws

    def get(self, role: str, id: str):
        return self.active.get(role, {}).get(id)

    async def send_personal(self, role: str, id: str, message: dict):
        ws = self.get(role, id)
        if ws:
            await ws.send_text(json.dumps(message))

    async def broadcast_to_role(self, role: str, message: dict):
        for ws in list(self.active.get(role, {}).values()):
            try:
                await ws.send_text(json.dumps(message))
            except:
                # ignore failures; disconnects handled elsewhere
                pass
