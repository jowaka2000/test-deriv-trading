import asyncio
import redis.asyncio as redis
import os
import json
from dotenv import load_dotenv

load_dotenv()

REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")

async def run_bot_logic(symbol):
    r = redis.from_url(REDIS_URL)
    pubsub = r.pubsub()
    
    # Subscribe to the specific ticker channel
    channel = f"ticker:{symbol}"
    await pubsub.subscribe(channel)
    
    print(f"🤖 Bot is now listening to {symbol}...")
    
    async for message in pubsub.listen():
        if message['type'] == 'message':
            data = json.loads(message['data'])
            price = data['p']
            # This is where your RSI / MACD logic will eventually live
            print(f"📊 Bot received {symbol} price: {price}. Analyzing...")

if __name__ == "__main__":
    # Test with Volatility 100
    asyncio.run(run_bot_logic("R_100"))