import asyncio
from app.database import AsyncSessionLocal, engine
from app.models import Base, Responder


async def seed():
    # ensure tables
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    # insert sample responders
    async with AsyncSessionLocal() as session:
        data = [
            {"name": "Team A - Sylhet North", "lat": 23.9096, "lon": 90.6711},
            {"name": "Team B - Sylhet South", "lat": 24.8880, "lon": 91.8710},
            {"name": "Team C - Sylhet East", "lat": 24.8930, "lon": 91.8830},
        ]

        for d in data:
            r = Responder(
                name=d["name"],
                lat=d["lat"],
                lon=d["lon"],
                status="available"
            )
            session.add(r)

        await session.commit()


if __name__ == "__main__":
    asyncio.run(seed())
