from typing import Dict

MOCK_ORDERS = {
    "ORD123": {"status": "shipped", "expected_delivery": "2025-12-10"},
    "ORD456": {"status": "processing", "expected_delivery": "2025-12-15"},
}

def get_order_status(order_id: str) -> Dict:
    order = MOCK_ORDERS.get(order_id)
    if not order:
        return {"order_id": order_id, "status": "not_found"}
    return {"order_id": order_id, **order}
