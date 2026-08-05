"""
Exchange Action Service Layer.

Executes simulated size exchange requests.
Converts to refund if requested size is out of stock per policy 4.3.
"""

import uuid
from typing import Optional
from app.core.logging import logger
from app.rules.eligibility_engine import EligibilityEngine
from app.schemas.exchange_schema import ExchangeActionResult
from app.services.order_service import OrderService, order_service as default_order_service


class ExchangeService:
    """Service orchestrating size exchange creation."""

    def __init__(self, order_srv: Optional[OrderService] = None):
        self.order_service = order_srv or default_order_service

    def create_exchange(
        self,
        order_id: str,
        sku: str,
        requested_size: str,
        reason: str = "fit_issue",
        requested_size_available: bool = True,
    ) -> ExchangeActionResult:
        """
        Evaluate exchange eligibility and create simulated size exchange authorization.
        """
        # 1. Fetch validated order
        order = self.order_service.lookup_order(order_id)

        # 2. Evaluate business rules
        eligibility = EligibilityEngine.evaluate_exchange_eligibility(
            order=order,
            sku=sku,
            requested_size=requested_size,
            requested_size_available=requested_size_available,
        )

        if not eligibility.eligible:
            logger.warning(f"Exchange denied for Order {order_id}, SKU {sku}: {eligibility.reason}")
            return ExchangeActionResult(
                success=False,
                exchange_id=None,
                action_type="refused",
                message=f"Exchange refused: {eligibility.reason}",
                notes=eligibility.notes,
            )

        if eligibility.action == "converted_to_refund":
            ret_id = f"RET-CONV-{uuid.uuid4().hex[:6].upper()}"
            logger.info(f"Exchange for Order {order_id}, SKU {sku} converted to refund {ret_id} due to size unavailability")
            return ExchangeActionResult(
                success=True,
                exchange_id=ret_id,
                action_type="converted_to_refund",
                message=f"Size '{requested_size}' is currently out of stock. Your exchange request was automatically converted to a refund authorization ({ret_id}) under policy section 4.3.",
                notes=eligibility.notes,
            )

        # Approved size exchange
        ex_id = f"EX-{uuid.uuid4().hex[:6].upper()}"
        logger.info(f"Successfully created exchange request {ex_id} for Order {order_id}, SKU {sku} to size {requested_size}")
        return ExchangeActionResult(
            success=True,
            exchange_id=ex_id,
            action_type="exchange_created",
            message=f"Size exchange authorization {ex_id} created for size '{requested_size}'. Replacement item will ship upon warehouse receipt.",
            notes=eligibility.notes,
        )


# Singleton Instance
exchange_service = ExchangeService()
