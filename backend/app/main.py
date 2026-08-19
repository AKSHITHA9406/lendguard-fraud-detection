from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.fraud import router as fraud_router
from app.api.dashboard import router as dashboard_router
from app.api.network import router as network_router

from app.database.connection import Base, engine
from app.models.fraud_alert import FraudAlert
from app.api.investigation import router as investigation_router

# Create database tables
Base.metadata.create_all(bind=engine)


app = FastAPI(
    title="LendGuard",
    description="Real-Time Behavioral & Network Fraud Intelligence",
    version="1.0.0"
)


# Allow React development servers
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:5174",
        "http://127.0.0.1:5174",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/", tags=["Health"])
def health_check():
    return {
        "message": "LendGuard API is running"
    }


app.include_router(fraud_router)
app.include_router(dashboard_router)
app.include_router(network_router)
app.include_router(investigation_router)