import asyncio
import websockets
import json
import os

# Use 1089 for testing (it's Deriv's standard public App ID)
DERIV_APP_ID = os.getenv("DERIV_APP_ID", "76107")
DERIV_URL = f"wss://ws.derivws.com/websockets/v3?app_id={DERIV_APP_ID}"

async def stream_ticks(symbols: list, callback_func):
    async for websocket in websockets.connect(DERIV_URL):
        try:
            # 1. Send subscriptions
            for symbol in symbols:
                await websocket.send(json.dumps({"ticks": symbol}))
                print(f"📡 Requesting ticks for: {symbol}")

            # 2. Keep-alive & Listen loop
            while True:
                response = await websocket.recv()
                data = json.loads(response)
                
                if "error" in data:
                    print(f"❌ Deriv Error: {data['error']['message']}")
                    break
                
                if "tick" in data:
                    await callback_func(data["tick"])
                    
        except websockets.ConnectionClosed:
            print("🔌 Connection lost. Retrying in 5 seconds...")
            await asyncio.sleep(5)
            continue # Reconnects due to 'async for'