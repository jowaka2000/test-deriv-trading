import asyncio
from shared.database.session import engine, Base
from shared.database.models import User, TradingProfile, UserAccount # Import all models

async def reset_database():
    async with engine.begin() as conn:
        print("Dropping all tables...")
        await conn.run_sync(Base.metadata.drop_all)
        
        print("Creating all tables with new schema...")
        await conn.run_sync(Base.metadata.create_all)
        
    print("Database reset successfully!")

if __name__ == "__main__":
    asyncio.run(reset_database())