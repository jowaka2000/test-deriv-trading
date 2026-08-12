from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from shared.database.session import get_db
from shared.database.models import User
from ...core.security import get_password_hash, create_access_token, verify_password
from pydantic import BaseModel, EmailStr
from fastapi.security import OAuth2PasswordRequestForm

router = APIRouter()

# Schemas for request/response
class UserCreate(BaseModel):
    full_name: str  
    email: EmailStr
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str
    
@router.post("/register", response_model=Token)
async def register(user_in: UserCreate, db: AsyncSession = Depends(get_db)):
    # 1. Check if user exists
    result = await db.execute(select(User).where(User.email == user_in.email))
    user = result.scalars().first()
    if user:
        raise HTTPException(status_code=400, detail="User already exists")
    
    # 2. Create new user (Including full_name)
    new_user = User(
        full_name=user_in.full_name,  # <--- Map the name from the request
        email=user_in.email,
        hashed_password=get_password_hash(user_in.password)
    )
    db.add(new_user)
    
    try:
        await db.commit()
        await db.refresh(new_user)
    except Exception as e:
        await db.rollback()
        raise HTTPException(status_code=500, detail="Database error during registration")
    
    # 3. Return token
    return {"access_token": create_access_token(new_user.id), "token_type": "bearer"}

class LoginRequest(BaseModel):
    email: str
    password: str

@router.post("/login")
async def login(
    data: LoginRequest, 
    db: AsyncSession = Depends(get_db)
):
    # 1. Find user by email
    result = await db.execute(select(User).where(User.email == data.email))
    user = result.scalars().first()

    # 2. Check if user exists and password is correct
    if not user or not verify_password(data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
        )

    # 3. Create JWT token
    access_token = create_access_token(user.id)
    
    return {"access_token": access_token, "token_type": "bearer"}