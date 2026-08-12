import asyncio
import json
import redis.asyncio as redis
import os
from dotenv import load_dotenv
from .deriv_client import stream_ticks

load_dotenv()

# Connect to Redis
REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")
redis_client = redis.from_url(REDIS_URL)

async def process_tick(tick_data):
    """
    Receives tick from Deriv and broadcasts it to Redis Pub/Sub.
    """
    symbol = tick_data.get("symbol")
    # Clean the data to save space
    payload = {
        "s": symbol,
        "p": tick_data.get("quote"),
        "t": tick_data.get("epoch")
    }
    
    # Broadcast to a channel named after the symbol (e.g., "R_100")
    channel_name = f"ticker:{symbol}"
    await redis_client.publish(channel_name, json.dumps(payload))
    
    # Also log to console for debugging
    print(f"📡 Broadcasted {symbol}: {payload['p']}")

async def start_ingestion():
    # You can add more symbols here as you scale
    symbols_to_watch = ["R_100", "R_50", "frxEURUSD"]
    
    try:
        await stream_ticks(symbols_to_watch, process_tick)
    except Exception as e:
        print(f"❌ Ingestion Error: {e}")
        # Wait and retry connection
        await asyncio.sleep(5)
        await start_ingestion()

if __name__ == "__main__":
    print("🚀 Data Ingestion Service started (Broadcasting to Redis)...")
    asyncio.run(start_ingestion())