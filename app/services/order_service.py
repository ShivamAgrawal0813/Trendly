"""
Order Service Layer.

Provides business-facing order operations wrapping OrderRepository.
"""

import re
from typing import List, Optional
from app.core.exceptions import ValidationException
from app.core.logging import logger
from app.models.order import OrderModel
from app.repositories.order_repository import OrderRepository, order_repository as default_repo

ORDER_ID_PATTERN = re.compile(r"^TR-\d{4}$")


class OrderService:
    """Business service layer for order domain queries."""

    def __init__(self, repository: Optional[OrderRepository] = None):
        self.repository = repository or default_repo

    def lookup_order(self, order_id: str) -> OrderModel:
        """
        Lookup an order by order_id.

        Validates Order ID format and existence. Returns OrderModel on success.
        Raises ValidationException if order_id is invalid or missing.
        """
        clean_order_id = order_id.strip().upper() if order_id else ""

        if not ORDER_ID_PATTERN.match(clean_order_id):
            logger.warning(f"Order lookup rejected due to invalid format: '{order_id}'")
            raise ValidationException(
                message=f"Invalid Order ID format: '{order_id}'. Order IDs must follow the format TR-XXXX (e.g. TR-4521).",
                details={"order_id": order_id, "pattern": "TR-XXXX"},
            )

        order = self.repository.get_order(clean_order_id)
        if not order:
            logger.warning(f"Order lookup failed for non-existent ID: '{clean_order_id}'")
            raise ValidationException(
                message=f"Order '{clean_order_id}' could not be found in our system.",
                details={"order_id": clean_order_id, "reason": "NOT_FOUND"},
            )

        logger.info(f"Order lookup successful for order_id={clean_order_id}, status={order.status}")
        return order

    def get_customer_orders(self, customer_id: str) -> List[OrderModel]:
        """Retrieve all orders for a customer."""
        clean_customer_id = customer_id.strip().upper() if customer_id else ""
        return self.repository.get_customer_orders(clean_customer_id)


# Module-level Singleton Instance
order_service = OrderService()
