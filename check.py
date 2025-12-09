import asyncio
from sqlalchemy import select
from app.database import AsyncSessionLocal
from app.models import Responder

async def check():
    async with AsyncSessionLocal() as session:
        q = await session.execute(select(Responder))
        for r in q.scalars().all():
            print(
                r.id,
                r.name,
                r.lat,
                r.lon,
                r.status,
                r.is_active
            )

if __name__ == "__main__":
    asyncio.run(check())
