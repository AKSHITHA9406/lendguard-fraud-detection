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

import logging
import time
import uuid

from fastapi import Request


logging.basicConfig(
    level=logging.INFO,
    format=(
        "%(asctime)s "
        "%(levelname)s "
        "%(name)s "
        "%(message)s"
    )
)

logger = logging.getLogger(
    "lendguard.api"
)


@app.middleware("http")
async def request_logging_middleware(
    request: Request,
    call_next
):

    request_id = str(
        uuid.uuid4()
    )

    start = time.perf_counter()

    try:

        response = await call_next(
            request
        )

        elapsed = (
            time.perf_counter() - start
        )

        logger.info(
            "request_id=%s "
            "method=%s "
            "path=%s "
            "status=%s "
            "latency_ms=%.2f",
            request_id,
            request.method,
            request.url.path,
            response.status_code,
            elapsed * 1000
        )

        response.headers[
            "X-Request-ID"
        ] = request_id

        return response

    except Exception:

        elapsed = (
            time.perf_counter() - start
        )

        logger.exception(
            "request_id=%s "
            "method=%s "
            "path=%s "
            "latency_ms=%.2f",
            request_id,
            request.method,
            request.url.path,
            elapsed * 1000
        )

        raise