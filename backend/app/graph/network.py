import os
import pandas as pd


PROJECT_DIR = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "../../..")
)

DATA_PATH = os.path.join(
    PROJECT_DIR,
    "data",
    "raw",
    "transactions.csv"
)


def load_transactions():
    return pd.read_csv(DATA_PATH)


def build_customer_network(customer_id: str):
    df = load_transactions()

    customer_df = df[
        df["customer_id"] == customer_id
    ]

    if customer_df.empty:
        return {
            "customer_id": customer_id,
            "nodes": [],
            "edges": [],
            "message": "Customer not found"
        }

    nodes = {}
    edges = []

    # Customer node
    customer_node_id = f"customer-{customer_id}"

    nodes[customer_node_id] = {
        "id": customer_node_id,
        "label": customer_id,
        "type": "customer"
    }

    # Find all devices and IPs associated with customer
    devices = customer_df["device_id"].dropna().unique()
    ips = customer_df["ip_id"].dropna().unique()

    # Device relationships
    for device_id in devices:

        device_node_id = f"device-{device_id}"

        nodes[device_node_id] = {
            "id": device_node_id,
            "label": str(device_id),
            "type": "device"
        }

        edges.append({
            "source": customer_node_id,
            "target": device_node_id,
            "relationship": "USES_DEVICE"
        })

        # Find other customers sharing this device
        related = df[
            (df["device_id"] == device_id) &
            (df["customer_id"] != customer_id)
        ]["customer_id"].dropna().unique()

        for related_customer in related:

            related_node_id = (
                f"customer-{related_customer}"
            )

            nodes[related_node_id] = {
                "id": related_node_id,
                "label": str(related_customer),
                "type": "customer"
            }

            edges.append({
                "source": device_node_id,
                "target": related_node_id,
                "relationship": "SHARED_DEVICE"
            })

    # IP relationships
    for ip_id in ips:

        ip_node_id = f"ip-{ip_id}"

        nodes[ip_node_id] = {
            "id": ip_node_id,
            "label": str(ip_id),
            "type": "ip"
        }

        edges.append({
            "source": customer_node_id,
            "target": ip_node_id,
            "relationship": "USES_IP"
        })

        # Other customers sharing IP
        related = df[
            (df["ip_id"] == ip_id) &
            (df["customer_id"] != customer_id)
        ]["customer_id"].dropna().unique()

        for related_customer in related:

            related_node_id = (
                f"customer-{related_customer}"
            )

            nodes[related_node_id] = {
                "id": related_node_id,
                "label": str(related_customer),
                "type": "customer"
            }

            edges.append({
                "source": ip_node_id,
                "target": related_node_id,
                "relationship": "SHARED_IP"
            })

    return {
        "customer_id": customer_id,
        "nodes": list(nodes.values()),
        "edges": edges
    }


def get_demo_fraud_ring():
    """
    Return a known synthetic fraud-ring network
    from the scenario-driven prototype dataset.
    """

    df = load_transactions()

    ring_df = df[
        df["fraud_scenario"] == "FRAUD_RING"
    ]

    if ring_df.empty:
        return {
            "customer_id": None,
            "nodes": [],
            "edges": [],
            "message": "No fraud-ring data found"
        }

    # Pick the customer with the most ring activity
    customer_id = (
        ring_df["customer_id"]
        .value_counts()
        .idxmax()
    )

    return build_customer_network(
        customer_id
    )