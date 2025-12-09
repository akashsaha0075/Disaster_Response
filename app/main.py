import os
from dotenv import load_dotenv
load_dotenv()

from fastapi import FastAPI, Depends, WebSocket, WebSocketDisconnect
from sqlalchemy.ext.asyncio import AsyncSession

from .database import Base, engine, get_session
from .models import Incident, Responder
from .schemas import ReportIn, PositionIn

from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

import requests
import json

# Import haversine
from .utils.nearest import find_nearest_responder, haversine as calculate_distance

# WebSocket manager
from .ws_manager import ConnectionManager
ws_manager = ConnectionManager()

app = FastAPI()

# Mount static folder
app.mount(
    "/static",
    StaticFiles(directory=os.path.join(os.path.dirname(__file__), "static")),
    name="static"
)


# ------------------------------------------------------
# STATIC HTML PAGES
# ------------------------------------------------------
@app.get("/reporter")
async def reporter_page():
    return FileResponse("app/static/reporter.html")

@app.get("/responder")
async def responder_page():
    return FileResponse("app/static/responder.html")

@app.get("/control")
async def control_center_page():
    return FileResponse("app/static/control.html")


# ------------------------------------------------------
# CREATE TABLES ON STARTUP
# ------------------------------------------------------
@app.on_event("startup")
async def on_startup():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


# ------------------------------------------------------
# 0. GEOCODE ENDPOINT  (NEW)
# ------------------------------------------------------
# @app.post("/geocode")
# async def geocode_endpoint(payload: dict):
#     """
#     This endpoint receives:
#         { "text": "I am stuck near Sylhet airport" }

#     Calls OpenAI → extracts lat/lon → returns:
#         { "reply": "...", "lat": 24.91, "lon": 91.90 }
#     """

#     text = payload.get("text", "")
#     OPENAI_KEY = os.getenv("OPENAI_API_KEY")

#     if not OPENAI_KEY:
#         return {"error": "Missing OPENAI_API_KEY environment variable"}

#     try:
#         r = requests.post(
#             "https://api.openai.com/v1/chat/completions",
#             headers={
#                 "Content-Type": "application/json",
#                 "Authorization": f"Bearer {OPENAI_KEY}"
#             },
#             json={
#                 "model": "gpt-4o-mini",
#                 "messages": [
#                     {
#                         "role": "system",
#                         "content": "Extract GPS coordinates from the text. "
#                                    "Return ONLY JSON: {reply:'', lat:null, lon:null}."
#                     },
#                     {"role": "user", "content": text}
#                 ]
#             }
#         )

#         data = r.json()
#         content = data["choices"][0]["message"]["content"]

#         # Must return valid JSON
#         return json.loads(content)

#     except Exception as e:
#         return {"error": str(e)}

@app.post("/geocode")
async def geocode(payload: dict):
    text = payload.get("text", "")

    try:
        # If using OpenAI or other NLP model
        reply = f"Received your message: {text}. Stay calm, help is coming."

        return {"reply": reply}

    except Exception as e:
        return {"reply": "I could not process that message, but help is on the way."}




# ------------------------------------------------------
# 1. REPORT INCIDENT
# ------------------------------------------------------
@app.post("/report")
async def report_incident(
    payload: ReportIn,
    session: AsyncSession = Depends(get_session)
):
    inc = Incident(
        reporter_id=payload.reporter_id,
        message=payload.message,
        lat=payload.lat,
        lon=payload.lon
    )
    session.add(inc)
    await session.commit()
    await session.refresh(inc)

    if payload.lat is None or payload.lon is None:
        return {
            "incident_id": inc.id,
            "message": "Incident recorded, but no coordinates provided."
        }

    # Find nearest responder
    nearest, dist_m, responders = await find_nearest_responder(
        session, payload.lat, payload.lon
    )

    # Debug distances
    print("---- Distance Debug ----")
    for r in responders:
        print(
            f"Responder {r.id} → "
            f"{calculate_distance(payload.lat, payload.lon, r.lat, r.lon)/1000:.4f} km"
        )
    print("------------------------")

    if not nearest:
        return {
            "incident_id": inc.id,
            "message": "No available responders found."
        }

    # Assign responder
    nearest.status = "busy"
    inc.assigned_responder_id = nearest.id
    inc.status = "assigned"

    session.add(nearest)
    session.add(inc)
    await session.commit()

    return {
        "incident_id": inc.id,
        "assigned_responder": {
            "id": nearest.id,
            "name": nearest.name,
            "phone": nearest.phone,
            "lat": nearest.lat,
            "lon": nearest.lon
        },
        "distance_m": dist_m
    }


# ------------------------------------------------------
# 2. UPDATE RESPONDER LOCATION
# ------------------------------------------------------
@app.post("/update_position")
async def update_position(
    p: PositionIn,
    session: AsyncSession = Depends(get_session)
):
    r = await session.get(Responder, p.responder_id)
    if not r:
        return {"error": "Responder not found"}

    r.lat = p.lat
    r.lon = p.lon
    await session.commit()

    return {"message": "Responder location updated successfully"}


# ------------------------------------------------------
# 3. ROOT
# ------------------------------------------------------
@app.get("/")
async def root():
    return {"message": "Disaster Responder API is running"}


# ------------------------------------------------------
# 4. WEBSOCKETS
# ------------------------------------------------------
@app.websocket("/ws/reporter/{incident_id}")
async def ws_reporter(websocket: WebSocket, incident_id: str):
    await ws_manager.connect("reporter", incident_id, websocket)
    try:
        while True:
            await websocket.receive_text()  # keep alive
    except WebSocketDisconnect:
        ws_manager.disconnect("reporter", incident_id)


@app.websocket("/ws/responder/{responder_id}")
async def ws_responder(websocket: WebSocket, responder_id: str):
    await ws_manager.connect("responder", responder_id, websocket)

    try:
        while True:
            raw = await websocket.receive_text()

            try:
                obj = json.loads(raw)
            except:
                continue

            # Live GPS forward
            if obj.get("type") == "position":
                incident_id = str(obj.get("incident_id"))

                data = {
                    "type": "responder_position",
                    "responder_id": responder_id,
                    "lat": obj.get("lat"),
                    "lon": obj.get("lon"),
                    "ts": obj.get("ts"),
                }

                await ws_manager.send_personal("reporter", incident_id, data)

    except WebSocketDisconnect:
        ws_manager.disconnect("responder", responder_id)
