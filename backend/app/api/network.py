from fastapi import APIRouter

from app.graph.network import (
    build_customer_network,
    get_demo_fraud_ring
)


router = APIRouter(
    prefix="/api/v1/network",
    tags=["Fraud Network"]
)


@router.get("/customer/{customer_id}")
def customer_network(customer_id: str):

    return build_customer_network(
        customer_id
    )


@router.get("/demo-ring")
def demo_fraud_ring():

    return get_demo_fraud_ring()