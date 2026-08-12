from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .api.v1 import auth
from .api.v1 import auth, accounts # Add accounts here
app = FastAPI(title="Trading Platform Gateway")


# Configure CORS
origins = [
    "http://localhost:5173", # Vite default
    "http://localhost:3000", # Create React App default
    "http://127.0.0.1:5173",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Include Routers
app.include_router(auth.router, prefix="/api/v1/auth", tags=["auth"])
app.include_router(accounts.router, prefix="/api/v1/accounts", tags=["accounts"])

@app.get("/")
def read_root():
    return {"status": "API Gateway is online"}