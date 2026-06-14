import asyncio
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from app.database import Base
from app.models.fisherman import Fisherman
from app.services.auth_service import hash_password

async def main():
    engine = create_async_engine("sqlite+aiosqlite:///./samudravanni.db")
    
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
        
    async_session = async_sessionmaker(engine, expire_on_commit=False)
    async with async_session() as db:
        user = Fisherman(
            name="Demo User",
            phone="9633995756",
            hashed_password=hash_password("1234"),
            home_port="Thiruvananthapuram",
            boat_type="Vallam",
            language="ml",
        )
        db.add(user)
        try:
            await db.commit()
            print("Successfully created demo user!")
        except Exception as e:
            print("Error:", e)

if __name__ == "__main__":
    asyncio.run(main())
