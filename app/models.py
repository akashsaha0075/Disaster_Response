# app/models.py
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey
from sqlalchemy.orm import declarative_base, relationship
from datetime import datetime

Base = declarative_base()


class Responder(Base):
    __tablename__ = 'responders'

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    phone = Column(String, nullable=True)
    lat = Column(Float, nullable=True)
    lon = Column(Float, nullable=True)
    status = Column(String, default='available')
    last_seen = Column(DateTime, default=datetime.utcnow)


class Incident(Base):
    __tablename__ = 'incidents'

    id = Column(Integer, primary_key=True, index=True)
    reporter_id = Column(Integer, nullable=True)
    message = Column(String, nullable=False)
    lat = Column(Float, nullable=True)
    lon = Column(Float, nullable=True)
    assigned_responder_id = Column(Integer, ForeignKey('responders.id'), nullable=True)
    status = Column(String, default='open')
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationship
    assigned_responder = relationship('Responder')
