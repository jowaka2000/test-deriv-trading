import asyncio
import json
import websockets
import redis.asyncio as redis
import os
from shared.database.session import AsyncSessionLocal
from shared.database.models import UserAccount
from sqlalchemy.future import select

# Load settings
REDIS_URL = "redis://localhost:6379/0"
DERIV_APP_ID = "1089" 

async def place_deriv_trade(token, symbol, action, amount):
    """Connects to Deriv using a user's token and places a trade."""
    url = f"wss://ws.derivws.com/websockets/v3?app_id={DERIV_APP_ID}"
    try:
        async with websockets.connect(url) as ws:
            # 1. Authorize
            await ws.send(json.dumps({"authorize": token}))
            auth_res = await ws.recv()
            auth_data = json.loads(auth_res)
            
            if "error" in auth_data:
                return {"status": "error", "msg": auth_data["error"]["message"]}

            # 2. Place Trade (Rise/Fall)
            # Deriv uses 'CALL' for Buy/Rise and 'PUT' for Sell/Fall
            contract_type = "CALL" if action == "BUY" else "PUT"
            
            trade_params = {
                "buy": 1,
                "price": amount,
                "parameters": {
                    "amount": amount,
                    "basis": "stake",
                    "contract_type": contract_type,
                    "currency": "USD",
                    "duration": 5,
                    "duration_unit": "t",
                    "symbol": symbol
                }
            }
            await ws.send(json.dumps(trade_params))
            res = await ws.recv()
            return json.loads(res)
    except Exception as e:
        return {"status": "error", "msg": str(e)}

async def run_execution_worker():
    r = redis.from_url(REDIS_URL)
    print("💸 Execution Service Online. Listening for signals on 'trade_queue'...")

    while True:
        # Wait for a signal (Blocking Pop)
        _, signal_raw = await r.blpop("trade_queue")
        signal = json.loads(signal_raw)
        
        symbol = signal['symbol']
        action = signal['action']
        bot_id = signal['bot_id']

        print(f"🎯 Signal Triggered: {action} on {symbol} (Bot: {bot_id})")

        # Query Database for all active accounts using this specific bot
        async with AsyncSessionLocal() as db:
            stmt = select(UserAccount).where(
                UserAccount.bot_id == bot_id, 
                UserAccount.is_active == True
            )
            result = await db.execute(stmt)
            accounts = result.scalars().all()

        if not accounts:
            print(f"⚠️ No active accounts found for bot {bot_id}. Skipping.")
            continue

        # Execute trades for all accounts concurrently
        tasks = []
        for acc in accounts:
            print(f"   -> Placing trade for User {acc.user_id} ({acc.account_type})")
            tasks.append(
                place_deriv_trade(acc.deriv_api_token, symbol, action, float(acc.trade_amount))
            )
        
        results = await asyncio.gather(*tasks)
        print(f"✅ Processed {len(results)} trades.")

if __name__ == "__main__":
    asyncio.run(run_execution_worker())