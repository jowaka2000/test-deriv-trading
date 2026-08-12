import asyncio
from shared.database.session import engine, Base
from shared.database.models import User, UserAccount

async def init_models():
    async with engine.begin() as conn:
        # This will create the tables in your Postgres DB
        await conn.run_sync(Base.metadata.create_all)
    print("✅ Database tables created successfully!")

if __name__ == "__main__":
    asyncio.run(init_models())