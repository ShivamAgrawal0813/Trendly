"""
Pure Python Business Eligibility Rules Engine.

Evaluates return, exchange, and refund eligibility deterministically.
Zero LLM, zero database calls, zero hallucination.
Python decides; LLM explains.
"""

from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field

from app.models.order import ItemModel, OrderModel

# Non-returnable categories per section 2.3 of trendly_policy.md
NON_RETURNABLE_CATEGORIES = {
    "innerwear",
    "jewellery",
    "jewelry",
    "beauty",
    "masks",
    "gift_cards",
    "socks",
}


class ReturnEligibilityResult(BaseModel):
    """Structured result of return eligibility calculation."""

    eligible: bool = Field(..., description="Whether the return is approved")
    reason: str = Field(..., description="Human readable explanation of decision")
    sku: Optional[str] = Field(default=None, description="Evaluated SKU")
    refund_type: str = Field(default="original_payment", description="Refund channel: original_payment, store_credit, or none")
    deductions: int = Field(default=0, description="Deductions in INR (e.g. 300 for missing shoe box)")
    shipping_fee_refunded: bool = Field(default=False, description="Whether original 99 shipping fee is refunded")
    notes: List[str] = Field(default_factory=list, description="Additional policy notes")


class ExchangeEligibilityResult(BaseModel):
    """Structured result of size exchange eligibility calculation."""

    eligible: bool = Field(..., description="Whether the size exchange is approved")
    reason: str = Field(..., description="Human readable explanation of decision")
    sku: Optional[str] = Field(default=None, description="Evaluated SKU")
    requested_size: Optional[str] = Field(default=None, description="Target size requested")
    action: str = Field(default="exchange_approved", description="Action: exchange_approved, converted_to_refund, or refused")
    notes: List[str] = Field(default_factory=list, description="Additional exchange policy notes")


class EligibilityEngine:
    """Pure Python Engine evaluating e-commerce policy rules."""

    @staticmethod
    def _parse_date(date_str: str) -> Optional[datetime]:
        """Helper to parse ISO timestamp or YYYY-MM-DD string."""
        if not date_str:
            return None
        clean_str = date_str.split("T")[0]
        try:
            return datetime.strptime(clean_str, "%Y-%m-%d")
        except ValueError:
            return None

    @classmethod
    def evaluate_return_eligibility(
        cls,
        order: OrderModel,
        sku: Optional[str] = None,
        return_reason: str = "change_of_mind",
        current_date_iso: Optional[str] = None,
        has_original_box: bool = True,
    ) -> ReturnEligibilityResult:
        """
        Evaluate deterministic return eligibility rules for an order/item.

        Rules:
        1. Order must be delivered.
        2. Must be within 30 calendar days of delivery date.
        3. Category must be returnable.
        4. Must not be marked final sale (final sale is size exchange only).
        5. Cannot return cancelled orders.
        """
        # Rule 1: Order Cancellation Check
        if order.status == "cancelled":
            return ReturnEligibilityResult(
                eligible=False,
                reason="Order is cancelled. No return can be raised against a cancelled order.",
                sku=sku,
                refund_type="none",
            )

        # Rule 2: Order Fulfillment Status Check
        if order.status != "delivered":
            if order.status == "lost_in_transit":
                return ReturnEligibilityResult(
                    eligible=False,
                    reason="Parcel is marked lost in transit. This is handled as a lost-parcel claim, not a standard return. Escalation required.",
                    sku=sku,
                    refund_type="none",
                    notes=["Requires human escalation under policy section 1.6"],
                )
            return ReturnEligibilityResult(
                eligible=False,
                reason=f"Order status is '{order.status}'. Items can only be returned after delivery.",
                sku=sku,
                refund_type="none",
            )

        if not order.delivered_at:
            return ReturnEligibilityResult(
                eligible=False,
                reason="Order delivery date is unconfirmed.",
                sku=sku,
                refund_type="none",
            )

        # Rule 3: 30 Calendar Day Window Check from delivered_at
        delivery_dt = cls._parse_date(order.delivered_at)
        curr_dt = cls._parse_date(current_date_iso) if current_date_iso else datetime.now(timezone.utc).replace(tzinfo=None)

        if delivery_dt and curr_dt:
            days_since_delivery = (curr_dt - delivery_dt).days
            if days_since_delivery > 30:
                return ReturnEligibilityResult(
                    eligible=False,
                    reason=f"Return window expired. Item was delivered {days_since_delivery} days ago (limit: 30 calendar days from delivery date).",
                    sku=sku,
                    refund_type="none",
                )

        # Target Item Resolution
        target_item: Optional[ItemModel] = None
        if sku:
            clean_sku = sku.strip().upper()
            for item in order.items:
                if item.sku.upper() == clean_sku or clean_sku in item.name.upper() or item.name.upper() in clean_sku:
                    target_item = item
                    break

        if not target_item and len(order.items) == 1:
            target_item = order.items[0]
            sku = target_item.sku

        if sku and not target_item:
            return ReturnEligibilityResult(
                eligible=False,
                reason=f"Item/SKU '{sku}' is not part of order '{order.order_id}'.",
                sku=sku,
                refund_type="none",
            )

        # Item-level checks if item identified
        if target_item:
            # Rule 4: Non-Returnable Category Check
            cat = target_item.category.lower()
            if cat in NON_RETURNABLE_CATEGORIES or "sock" in target_item.name.lower():
                return ReturnEligibilityResult(
                    eligible=False,
                    reason=f"Item '{target_item.name}' in category '{target_item.category}' is non-returnable for hygiene and safety reasons.",
                    sku=sku,
                    refund_type="none",
                )

            # Rule 5: Final Sale Item Check
            if target_item.final_sale:
                return ReturnEligibilityResult(
                    eligible=False,
                    reason=f"Item '{target_item.name}' is marked FINAL SALE. Final sale items are eligible for size exchange only — no refunds or store credit.",
                    sku=sku,
                    refund_type="none",
                    notes=["Eligible for size exchange only under policy section 2.4"],
                )

        # Fee & Deduction Calculations
        deductions = 0
        notes = []
        if target_item and target_item.category.lower() == "footwear" and not has_original_box:
            deductions += 300
            notes.append("₹300 deduction applied for missing original shoe box")

        # Refund Channel Resolution
        payment_method = order.payment_method.lower()
        if payment_method in ["credit_card", "prepaid_card"]:
            refund_type = "original_card"
        elif payment_method == "upi":
            refund_type = "upi"
        elif payment_method == "cash_on_delivery":
            refund_type = "bank_transfer_or_store_credit"
            notes.append("COD refunds require bank details collected via secure link by a human agent")
        else:
            refund_type = "store_credit"

        # Shipping Fee Refund (Only for Trendly error)
        is_trendly_error = return_reason in ["damaged_item", "wrong_item", "defective_item"]

        return ReturnEligibilityResult(
            eligible=True,
            reason="Item is eligible for return within the 30-day window.",
            sku=sku,
            refund_type=refund_type,
            deductions=deductions,
            shipping_fee_refunded=is_trendly_error,
            notes=notes,
        )

    @classmethod
    def evaluate_exchange_eligibility(
        cls,
        order: OrderModel,
        sku: str,
        requested_size: str,
        exchange_type: str = "size",
        current_date_iso: Optional[str] = None,
        requested_size_available: bool = True,
    ) -> ExchangeEligibilityResult:
        """
        Evaluate deterministic size exchange rules.

        Rules:
        1. Size exchanges ONLY (no color/style exchanges).
        2. Must be delivered & within 30 days.
        3. Item category must be returnable/exchangeable.
        4. If size unavailable -> converts to refund automatically under policy rule 4.3.
        """
        # Rule 1: Scope check (Size exchange only)
        if exchange_type.lower() != "size":
            return ExchangeEligibilityResult(
                eligible=False,
                reason="Trendly policy offers size exchanges only — not colour or style exchanges. To change colour or style, please return the item and place a new order.",
                sku=sku,
                requested_size=requested_size,
                action="refused",
            )

        # Rule 2: Order & Delivery window checks
        if order.status != "delivered" or not order.delivered_at:
            return ExchangeEligibilityResult(
                eligible=False,
                reason="Size exchanges can only be raised for delivered orders.",
                sku=sku,
                requested_size=requested_size,
                action="refused",
            )

        delivery_dt = cls._parse_date(order.delivered_at)
        curr_dt = cls._parse_date(current_date_iso) if current_date_iso else datetime.now(timezone.utc).replace(tzinfo=None)

        if delivery_dt and curr_dt:
            days = (curr_dt - delivery_dt).days
            if days > 30:
                return ExchangeEligibilityResult(
                    eligible=False,
                    reason=f"Exchange window expired ({days} days since delivery, limit: 30 days).",
                    sku=sku,
                    requested_size=requested_size,
                    action="refused",
                )

        # Rule 3: Find target item (by SKU, item name, or single-item fallback)
        target_item: Optional[ItemModel] = None
        if sku:
            clean_sku = sku.strip().upper()
            for item in order.items:
                if item.sku.upper() == clean_sku or clean_sku in item.name.upper() or item.name.upper() in clean_sku:
                    target_item = item
                    break

        if not target_item and len(order.items) == 1:
            target_item = order.items[0]
            sku = target_item.sku

        if not target_item:
            return ExchangeEligibilityResult(
                eligible=False,
                reason=f"Item/SKU '{sku}' is not part of order '{order.order_id}'.",
                sku=sku,
                requested_size=requested_size,
                action="refused",
            )

        # Rule 4: Category hygiene check
        if target_item.category.lower() in NON_RETURNABLE_CATEGORIES:
            return ExchangeEligibilityResult(
                eligible=False,
                reason=f"Item '{target_item.name}' in category '{target_item.category}' is non-exchangeable for hygiene reasons.",
                sku=sku,
                requested_size=requested_size,
                action="refused",
            )

        # Rule 5: Stock Availability check
        if not requested_size_available:
            return ExchangeEligibilityResult(
                eligible=True,
                reason=f"Requested size '{requested_size}' is currently unavailable. As per section 4.3 of policy, your exchange request is automatically converted to a refund.",
                sku=sku,
                requested_size=requested_size,
                action="converted_to_refund",
                notes=["Automatic conversion to refund under section 4.3"],
            )

        return ExchangeEligibilityResult(
            eligible=True,
            reason=f"Size exchange approved for '{target_item.name}' to size '{requested_size}'.",
            sku=sku,
            requested_size=requested_size,
            action="exchange_approved",
        )
