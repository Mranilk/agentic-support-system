from typing import Dict, Any

from app.tools.mock_crm_tool import get_order_status

class OrderAgent:
    """
    Uses mock CRM tool to fetch order information.
    """

    def run(self, order_id: str) -> Dict[str, Any]:
        info = get_order_status(order_id)
        return {
            "source": "order_agent",
            "order_info": info,
        }
