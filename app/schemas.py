from pydantic import BaseModel
from typing import Optional


# -----------------------------
# Responder Base Schema
# -----------------------------
class ResponderBase(BaseModel):
    name: str
    latitude: float
    longitude: float
    skills: Optional[str] = None   # optional: first-aid, fire, rescue etc.


# -----------------------------
# Create New Responder
# -----------------------------
class ResponderCreate(ResponderBase):
    pass


# -----------------------------
# Response Schema (DB returns)
# -----------------------------
class Responder(ResponderBase):
    id: int

    class Config:
        orm_mode = True


# -----------------------------
# Schema for Nearest Responder Output
# -----------------------------
class NearestResponder(BaseModel):
    responder: Responder
    distance_km: float


# app/schemas.py



class ReportIn(BaseModel):
    reporter_id: int
    message: str
    lat: Optional[float] = None
    lon: Optional[float] = None


class PositionIn(BaseModel):
    responder_id: int
    lat: float
    lon: float
