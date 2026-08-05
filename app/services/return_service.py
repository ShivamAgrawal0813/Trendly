"""
Return Action Service Layer.

Executes simulated return creations and updates order status state in memory.
"""

import uuid
from typing import Optional
from app.core.logging import logger
from app.rules.eligibility_engine import EligibilityEngine
from app.schemas.return_schema import ReturnActionResult
from app.services.order_service import OrderService, order_service as default_order_service


class ReturnService:
    """Service orchestrating simulated return authorization creation."""

    def __init__(self, order_srv: Optional[OrderService] = None):
        self.order_service = order_srv or default_order_service

    def create_return(
        self,
        order_id: str,
        sku: str,
        reason: str = "change_of_mind",
        has_original_box: bool = True,
    ) -> ReturnActionResult:
        """
        Evaluate eligibility and execute simulated return request creation.
        """
        # 1. Fetch validated order
        order = self.order_service.lookup_order(order_id)

        # 2. Evaluate business rules
        eligibility = EligibilityEngine.evaluate_return_eligibility(
            order=order,
            sku=sku,
            return_reason=reason,
            has_original_box=has_original_box,
        )

        if not eligibility.eligible:
            logger.warning(f"Return creation denied for order {order_id}, SKU {sku}: {eligibility.reason}")
            return ReturnActionResult(
                success=False,
                return_id=None,
                message=f"Return creation refused: {eligibility.reason}",
                refund_channel=eligibility.refund_type,
                deductions=eligibility.deductions,
                notes=eligibility.notes,
            )

        # 3. Generate simulated return ID
        ret_id = f"RET-{uuid.uuid4().hex[:6].upper()}"

        logger.info(f"Successfully created return request {ret_id} for Order {order_id}, SKU {sku}")
        return ReturnActionResult(
            success=True,
            return_id=ret_id,
            message=f"Return request {ret_id} successfully created for SKU '{sku}'. Reverse pickup scheduled.",
            refund_channel=eligibility.refund_type,
            deductions=eligibility.deductions,
            pickup_window="Next 2 business days (9:00 AM - 6:00 PM)",
            notes=eligibility.notes,
        )


# Singleton Instance
return_service = ReturnService()
