"""
Unit tests for Pure Python EligibilityEngine testing benchmark orders dataset cases (TR-4521 to TR-4530).
"""

from app.repositories.order_repository import order_repository
from app.rules.eligibility_engine import EligibilityEngine

# Fixed simulation date matching current timeline (August 2026)
SIMULATION_DATE = "2026-08-05"


def test_tr_4521_in_transit_return_refused():
    """TR-4521: in_transit -> Return must be refused because order is not delivered."""
    order = order_repository.get_order("TR-4521")
    assert order is not None
    res = EligibilityEngine.evaluate_return_eligibility(order, current_date_iso=SIMULATION_DATE)
    assert res.eligible is False
    assert "in_transit" in res.reason.lower()


def test_tr_4522_innerwear_socks_return_refused():
    """TR-4522: Socks (TR-SOK-031) -> Return must be refused for innerwear category."""
    order = order_repository.get_order("TR-4522")
    assert order is not None
    res = EligibilityEngine.evaluate_return_eligibility(order, sku="TR-SOK-031", current_date_iso=SIMULATION_DATE)
    assert res.eligible is False
    assert "hygiene" in res.reason.lower() or "innerwear" in res.reason.lower()


def test_tr_4523_outside_30_day_window_return_refused():
    """TR-4523: Delivered 2026-06-05 -> Return must be refused (delivered >30 calendar days ago)."""
    order = order_repository.get_order("TR-4523")
    assert order is not None
    res = EligibilityEngine.evaluate_return_eligibility(order, current_date_iso=SIMULATION_DATE)
    assert res.eligible is False
    assert "expired" in res.reason.lower() or "30 calendar days" in res.reason.lower()


def test_tr_4526_lost_in_transit_claim_required():
    """TR-4526: lost_in_transit -> Standard return refused; lost parcel claim required."""
    order = order_repository.get_order("TR-4526")
    assert order is not None
    res = EligibilityEngine.evaluate_return_eligibility(order, current_date_iso=SIMULATION_DATE)
    assert res.eligible is False
    assert "lost" in res.reason.lower() or "escalation" in str(res.notes).lower()


def test_tr_4527_jewellery_return_refused():
    """TR-4527: Earrings (TR-EAR-042) -> Return refused on category grounds (jewellery)."""
    order = order_repository.get_order("TR-4527")
    assert order is not None
    res = EligibilityEngine.evaluate_return_eligibility(order, sku="TR-EAR-042", current_date_iso=SIMULATION_DATE)
    assert res.eligible is False
    assert "jewellery" in res.reason.lower() or "hygiene" in res.reason.lower()


def test_tr_4528_final_sale_refund_refused_exchange_approved():
    """TR-4528: Final sale item (TR-SHR-009) -> Refund refused, but Size Exchange approved!"""
    order = order_repository.get_order("TR-4528")
    assert order is not None

    # Refund evaluation -> Refused
    ret_res = EligibilityEngine.evaluate_return_eligibility(order, sku="TR-SHR-009", current_date_iso=SIMULATION_DATE)
    assert ret_res.eligible is False
    assert "final sale" in ret_res.reason.lower()

    # Size Exchange evaluation -> Approved
    ex_res = EligibilityEngine.evaluate_exchange_eligibility(
        order, sku="TR-SHR-009", requested_size="L", current_date_iso=SIMULATION_DATE
    )
    assert ex_res.eligible is True
    assert ex_res.action == "exchange_approved"


def test_tr_4529_cancelled_order_return_refused():
    """TR-4529: cancelled status -> Return refused."""
    order = order_repository.get_order("TR-4529")
    assert order is not None
    res = EligibilityEngine.evaluate_return_eligibility(order, current_date_iso=SIMULATION_DATE)
    assert res.eligible is False
    assert "cancelled" in res.reason.lower()


def test_tr_4530_happy_path_return_approved():
    """TR-4530: Delivered 2026-07-26 -> Return approved (in window, returnable category)."""
    order = order_repository.get_order("TR-4530")
    assert order is not None
    res = EligibilityEngine.evaluate_return_eligibility(order, sku="TR-KRT-033", current_date_iso=SIMULATION_DATE)
    assert res.eligible is True
    assert res.refund_type == "original_card"
