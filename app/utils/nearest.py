import math
from sqlalchemy import select
from app.models import Responder


def haversine(lat1, lon1, lat2, lon2):
    R = 6371000  # meters
    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)

    a = math.sin(dphi / 2) ** 2 + \
        math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2) ** 2

    return R * 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))


async def find_nearest_responder(session, lat, lon):
    # GET ALL FREE RESPONDERS
    result = await session.execute(
        select(Responder).where(Responder.status == "available")
    )

    responders = result.scalars().all()   # always list

    if not responders:
        return None, None, []  # <-- return empty list

    nearest = None
    min_dist = float("inf")

    for r in responders:
        d = haversine(lat, lon, r.lat, r.lon)
        if d < min_dist:
            min_dist = d
            nearest = r

    # RETURN 3 THINGS (required by main.py)
    return nearest, min_dist, responders
