"""Lightweight REST-like Order API simulation for automated QA contract testing."""

from dataclasses import dataclass, field


@dataclass
class OrderAPI:
    customers: dict[str, dict] = field(default_factory=lambda: {
        "CUST-00001": {"name": "Ananya R", "region": "South", "tier": "Gold"},
        "CUST-00002": {"name": "Karthik M", "region": "East", "tier": "Standard"},
    })
    skus: dict[str, dict] = field(default_factory=lambda: {
        "SKU-0001": {"price": 1500.0, "stock": 20},
        "SKU-0002": {"price": 450.0, "stock": 0},
    })
    orders: dict[str, dict] = field(default_factory=dict)
    idempotency_keys: dict[str, str] = field(default_factory=dict)

    def get_customer(self, customer_id: str) -> tuple[int, dict]:
        if not customer_id or not customer_id.startswith("CUST-"):
            return 400, {"error": "INVALID_CUSTOMER_ID"}
        if customer_id not in self.customers:
            return 404, {"error": "CUSTOMER_NOT_FOUND"}
        return 200, {"customer_id": customer_id, **self.customers[customer_id]}

    def create_order(self, payload: dict, idempotency_key: str | None = None) -> tuple[int, dict]:
        if idempotency_key and idempotency_key in self.idempotency_keys:
            oid = self.idempotency_keys[idempotency_key]
            return 409, {"error": "DUPLICATE_IDEMPOTENCY_KEY", "existing_order_id": oid}

        required = ("customer_id", "sku_id", "quantity", "pincode")
        for field_name in required:
            if field_name not in payload or payload[field_name] in (None, ""):
                return 400, {"error": f"MISSING_{field_name.upper()}"}

        cid = payload["customer_id"]
        sid = payload["sku_id"]
        qty = payload["quantity"]
        pin = str(payload["pincode"])

        if cid not in self.customers:
            return 404, {"error": "CUSTOMER_NOT_FOUND"}
        if sid not in self.skus:
            return 404, {"error": "SKU_NOT_FOUND"}
        if not isinstance(qty, int) or qty <= 0:
            return 400, {"error": "INVALID_QUANTITY"}
        if len(pin) != 6 or not pin.isdigit():
            return 400, {"error": "INVALID_PINCODE"}
        if self.skus[sid]["stock"] < qty:
            return 400, {"error": "INSUFFICIENT_STOCK"}

        self.skus[sid]["stock"] -= qty
        oid = f"ORD-{len(self.orders) + 1:05d}"
        total = round(self.skus[sid]["price"] * qty, 2)
        order = {"order_id": oid, "customer_id": cid, "sku_id": sid, "quantity": qty, "total": total, "status": "CREATED"}
        self.orders[oid] = order
        if idempotency_key:
            self.idempotency_keys[idempotency_key] = oid
        return 201, order

    def get_order(self, order_id: str) -> tuple[int, dict]:
        if order_id not in self.orders:
            return 404, {"error": "ORDER_NOT_FOUND"}
        return 200, self.orders[order_id]
