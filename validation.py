"""Row validation for the SalesClean report generator.

validate_row converts the two numeric fields and applies the five business
rules. A failed rule raises ValueError with a message that names the field and
the raw value, so the caller can record a clear reason and keep going.
"""

ALLOWED_STATUSES = ("paid", "pending", "refunded", "cancelled")


def _to_int(raw_value):
    """Convert a quantity to int, or raise ValueError naming the raw value."""
    try:
        return int(raw_value)
    except (TypeError, ValueError):
        raise ValueError(f"quantity is not a whole number: {raw_value}") from None


def _to_float(raw_value):
    """Convert a price to float, or raise ValueError naming the raw value."""
    try:
        return float(raw_value)
    except (TypeError, ValueError):
        raise ValueError(f"price is not a number: {raw_value}") from None


def validate_row(row, seen_ids):
    """Return the row with numeric fields and line_total, or raise ValueError."""
    quantity = _to_int(row["quantity"])
    unit_price = _to_float(row["unit_price"])

    if not row["customer_name"]:
        raise ValueError("missing customer")
    if quantity <= 0:
        raise ValueError(f"quantity must be positive, got {quantity}")
    if unit_price <= 0:
        raise ValueError(f"price must be positive, got {unit_price}")
    if row["status"] not in ALLOWED_STATUSES:
        raise ValueError(f"unknown status: {row['status']}")
    if row["transaction_id"] in seen_ids:
        raise ValueError(f"duplicate transaction_id: {row['transaction_id']}")

    validated = dict(row)
    validated["quantity"] = quantity
    validated["unit_price"] = unit_price
    validated["line_total"] = round(quantity * unit_price, 2)
    return validated
