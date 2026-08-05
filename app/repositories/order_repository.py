"""
Order Repository Layer.

Handles read-only in-memory storage and retrieval of order data loaded from orders.json.
Contains zero business logic or eligibility rules.
"""

import json
from pathlib import Path
from typing import Dict, List, Optional

from app.core.config import settings
from app.core.exceptions import ConfigurationException
from app.core.logging import logger
from app.models.order import OrderModel


class OrderRepository:
    """Read-only data access layer for customer order records."""

    def __init__(self, data_path: Optional[str] = None):
        self.data_path = Path(data_path or settings.ORDERS_FILE_PATH)
        self._orders: Dict[str, OrderModel] = {}
        self._load_orders()

    def _load_orders(self) -> None:
        """Load and parse orders.json dataset into memory."""
        if not self.data_path.exists():
            logger.error(f"Orders dataset file not found at path: {self.data_path}")
            raise ConfigurationException(f"Orders dataset file not found at {self.data_path}")

        try:
            with open(self.data_path, "r", encoding="utf-8") as f:
                raw_data = json.load(f)

            orders_list = raw_data.get("orders", [])
            for order_dict in orders_list:
                order = OrderModel.model_validate(order_dict)
                self._orders[order.order_id] = order

            logger.info(f"Successfully loaded {len(self._orders)} orders into memory from {self.data_path}")
        except Exception as e:
            logger.error(f"Failed to parse orders dataset: {str(e)}")
            raise ConfigurationException(f"Failed to parse orders dataset: {str(e)}") from e

    def get_order(self, order_id: str) -> Optional[OrderModel]:
        """
        Retrieve an order by unique Order ID (e.g. TR-4521).
        Returns None if order does not exist.
        """
        return self._orders.get(order_id)

    def get_customer_orders(self, customer_id: str) -> List[OrderModel]:
        """Retrieve all orders placed by a specific customer ID (e.g. C-100)."""
        return [order for order in self._orders.values() if order.customer_id == customer_id]

    def exists(self, order_id: str) -> bool:
        """Check whether an order ID exists in the dataset."""
        return order_id in self._orders

    def get_all_orders(self) -> List[OrderModel]:
        """Return full list of loaded orders."""
        return list(self._orders.values())


# Module-level Singleton Instance for global access
order_repository = OrderRepository()
