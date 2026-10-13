"""REST API Contract, Status Code & Negative Input QA Suite."""

import pytest
from src.mock_order_api import OrderAPI


@pytest.fixture
def api():
    return OrderAPI()


@pytest.mark.parametrize("cid,expected_code", [
    ("CUST-00001", 200),
    ("CUST-00002", 200),
    ("CUST-99999", 404),
    ("BADID", 400),
    ("", 400),
])
def test_get_customer_status_codes(api, cid, expected_code):
    code, body = api.get_customer(cid)
    assert code == expected_code
    if code == 200:
        assert {"customer_id", "name", "region", "tier"}.issubset(body.keys())


def test_create_order_201_and_fetch_200(api):
    code, body = api.create_order(
        {"customer_id": "CUST-00001", "sku_id": "SKU-0001", "quantity": 2, "pincode": "600001"},
        idempotency_key="req-01",
    )
    assert code == 201
    assert body["total"] == 3000.0
    assert body["status"] == "CREATED"
    g_code, g_body = api.get_order(body["order_id"])
    assert g_code == 200 and g_body["order_id"] == body["order_id"]


def test_duplicate_idempotency_returns_409(api):
    payload = {"customer_id": "CUST-00001", "sku_id": "SKU-0001", "quantity": 1, "pincode": "600001"}
    c1, b1 = api.create_order(payload, idempotency_key="dup-key-1")
    c2, b2 = api.create_order(payload, idempotency_key="dup-key-1")
    assert c1 == 201 and c2 == 409
    assert b2["existing_order_id"] == b1["order_id"]


@pytest.mark.parametrize("bad_payload,expected_err", [
    ({"sku_id": "SKU-0001", "quantity": 1, "pincode": "600001"}, "MISSING_CUSTOMER_ID"),
    ({"customer_id": "CUST-00001", "quantity": 1, "pincode": "600001"}, "MISSING_SKU_ID"),
    ({"customer_id": "CUST-00001", "sku_id": "SKU-0001", "pincode": "600001"}, "MISSING_QUANTITY"),
    ({"customer_id": "CUST-00001", "sku_id": "SKU-0001", "quantity": 0, "pincode": "600001"}, "INVALID_QUANTITY"),
    ({"customer_id": "CUST-00001", "sku_id": "SKU-0001", "quantity": -3, "pincode": "600001"}, "INVALID_QUANTITY"),
    ({"customer_id": "CUST-00001", "sku_id": "SKU-0001", "quantity": 1, "pincode": "6000"}, "INVALID_PINCODE"),
    ({"customer_id": "CUST-00001", "sku_id": "SKU-0001", "quantity": 1, "pincode": "ABC123"}, "INVALID_PINCODE"),
    ({"customer_id": "CUST-00001", "sku_id": "SKU-0002", "quantity": 1, "pincode": "600001"}, "INSUFFICIENT_STOCK"),
])
def test_create_order_400_bad_inputs(api, bad_payload, expected_err):
    code, body = api.create_order(bad_payload)
    assert code == 400 and body["error"] == expected_err


def test_unknown_customer_or_sku_returns_404(api):
    c1, _ = api.create_order({"customer_id": "CUST-88888", "sku_id": "SKU-0001", "quantity": 1, "pincode": "600001"})
    c2, _ = api.create_order({"customer_id": "CUST-00001", "sku_id": "SKU-8888", "quantity": 1, "pincode": "600001"})
    c3, _ = api.get_order("ORD-99999")
    assert c1 == 404 and c2 == 404 and c3 == 404
