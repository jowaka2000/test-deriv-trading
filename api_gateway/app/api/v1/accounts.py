from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from shared.database.session import get_db
from shared.database.models import UserAccount, TradingProfile
from pydantic import BaseModel
from typing import Optional
from ...core.deps import get_current_user

router = APIRouter()

# --- SCHEMAS ---

class BotSettingsUpdate(BaseModel):
    account_type: Optional[str] = None
    trade_amount: Optional[float] = None
    stop_loss: Optional[float] = None
    take_profit: Optional[float] = None
    trade_intensity: Optional[str] = None
    is_active: Optional[bool] = None

class ProfileUpdate(BaseModel):
    deriv_app_id: str
    deriv_token: str

# --- ROUTES ---

@router.patch("/bot-settings/{bot_id}")
async def update_bot_settings(
    bot_id: str,
    settings: BotSettingsUpdate,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """
    Handles the auto-save and manual updates from the ShowBot page.
    """
    # 1. Find the existing account for this user and bot
    result = await db.execute(
        select(UserAccount).where(
            UserAccount.user_id == current_user.id,
            UserAccount.bot_id == bot_id
        )
    )
    account = result.scalars().first()

    # 2. If it doesn't exist, create it (Initialization)
    if not account:
        account = UserAccount(
            user_id=current_user.id,
            bot_id=bot_id,
            symbol="R_100", # Default for new bot accounts
        )
        db.add(account)

    # 3. Update only the fields provided by the frontend
    update_data = settings.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(account, key, value)

    await db.commit()
    await db.refresh(account)
    
    return {"status": "success", "account": {
        "bot_id": account.bot_id,
        "is_active": account.is_active,
        "trade_intensity": account.trade_intensity
    }}

@router.post("/activate-bot")
async def activate_bot(
    settings: BotSettingsUpdate, # Reusing the schema
    bot_id_body: str = None, # If bot_id is in body
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """
    Final deployment trigger.
    """
    # Logic to handle the "START ENGINE" button
    # You can combine this with the patch logic or keep it separate
    pass

@router.post("/update-keys")
async def update_keys(
    data: ProfileUpdate, 
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_user)
):
    # Check if profile exists
    result = await db.execute(
        select(TradingProfile).where(TradingProfile.user_id == current_user.id)
    )
    profile = result.scalars().first()

    if not profile:
        profile = TradingProfile(user_id=current_user.id)
        db.add(profile)

    profile.deriv_app_id = data.deriv_app_id
    profile.deriv_token = data.deriv_token
    
    await db.commit()
    return {"status": "success", "message": "Trading keys updated"}