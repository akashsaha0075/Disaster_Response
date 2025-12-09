# app/crud.py
from sqlalchemy import select, update
from .models import Responder, Incident
from .utils import haversine_meters


async def get_all_available_responders(session):
    q = await session.execute(
        select(Responder).where(Responder.status == "available")
    )
    return q.scalars().all()


async def find_nearest_responder(session, lat, lon):
    responders = await get_all_available_responders(session)

    nearest = None
    best = float("inf")

    for r in responders:
        if r.lat is None or r.lon is None:
            continue

        d = haversine_meters(lat, lon, r.lat, r.lon)

        if d < best:
            best = d
            nearest = r

    return nearest, best


async def create_tables(engine):
    # synchronous metadata create_all is fine inside an async context with run_sync
    from sqlalchemy.ext.asyncio import AsyncEngine

    if isinstance(engine, AsyncEngine):
        async with engine.begin() as conn:
            await conn.run_sync(
                lambda sync_conn: __import__("app.models").app.models.Base.metadata.create_all(sync_conn)
            )
