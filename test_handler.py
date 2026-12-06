import pytest
from decimal import Decimal
from handler import execute_action, handle_webhook

@pytest.fixture
def tenant_ctx():
    return {"tenant_id": "ml_sentinel_01"}

def test_calculate_sku_net_margin_invariants(tenant_ctx):
    """Test primary calculation logic with specific numeric invariants."""
    payload = {
        "sale_price": 120.0,
        "landed_cost_brl": 45.5,
        "tax_regime": "simples_nacional",
        "storage_fee_daily": 0.12,
        "min_margin_threshold": 0.15
    }
    result = execute_action("calculate_sku_net_margin", payload, tenant_ctx)
    
    data = result["data"]
    # Fees: (120 * 0.19) + 0 = 22.8
    # Taxes: 120 * 0.06 = 7.2
    # Storage: 0.12 * 30 = 3.6
    # Total Costs: 45.5 + 22.8 + 7.2 + 3.6 = 79.1
    # Net Profit: 120 - 79.1 = 40.9
    assert data["net_profit"] == 40.9
    assert data["breakdown"]["fees"] == 22.8
    assert data["breakdown"]["taxes"] == 7.2
    assert data["alert_required"] is False

def test_actions_edge_cases(tenant_ctx):
    """Test secondary actions and boundary conditions."""
    # Test trigger_repricing_floor_alert
    res_alert = execute_action("trigger_repricing_floor_alert", {"listing_id": "MLB999"}, tenant_ctx)
    assert res_alert["status"] == "alert_dispatched"
    assert res_alert["listing_id"] == "MLB999"

    # Test sync_payout_reconciliation
    res_sync = execute_action("sync_payout_reconciliation", {}, tenant_ctx)
    assert res_sync["status"] == "synced"
    assert "timestamp" in res_sync

    # Test unknown action
    res_unknown = execute_action("invalid_action", {}, tenant_ctx)
    assert res_unknown["status"] == "unknown_action"

def test_handle_webhook_flow(tenant_ctx):
    """Test webhook classification and processing."""
    # Test valid handled event
    payload = {"order_id": "12345"}
    result = handle_webhook("orders/paid", payload, tenant_ctx)
    assert result["handled"] is True
    assert result["event_type"] == "orders/paid"
    assert result["result"]["action"] == "sync_payout_reconciliation"

    # Test unhandled event
    result_unhandled = handle_webhook("unknown.event", {}, tenant_ctx)
    assert result_unhandled["handled"] is False

def test_boundary_and_zero_values(tenant_ctx):
    """Test resilience against zero values and threshold boundaries."""
    # Test low revenue triggering fixed fee (6.00)
    # Price 50.0 < 79.0 threshold
    payload = {
        "sale_price": 50.0,
        "landed_cost_brl": 0.0,
        "tax_regime": "simples_nacional",
        "storage_fee_daily": 0.0
    }
    result = execute_action("calculate_sku_net_margin", payload, tenant_ctx)
    
    # Fees: (50 * 0.19) + 6.0 = 9.5 + 6.0 = 15.5
    # Taxes: 50 * 0.06 = 3.0
    # Net: 50 - 15.5 - 3.0 = 31.5
    assert result["data"]["net_profit"] == 31.5
    assert result["data"]["breakdown"]["fees"] == 15.5

    # Test high margin threshold alert
    payload["min_margin_threshold"] = 0.99
    result_alert = execute_action("calculate_sku_net_margin", payload, tenant_ctx)
    assert result_alert["data"]["alert_required"] is True

def test_tax_regime_variation(tenant_ctx):
    """Verify tax calculation logic for different regimes."""
    payload = {"sale_price": 100.0, "landed_cost_brl": 0, "tax_regime": "lucro_presumido"}
    result = execute_action("calculate_sku_net_margin", payload, tenant_ctx)
    # Fees: 19.0, Tax: 16.0
    assert result["data"]["breakdown"]["taxes"] == 16.0