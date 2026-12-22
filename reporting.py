"""Pure summary functions for the SalesClean report generator.

Every function takes the list of valid rows and returns a value. No function
here prints or reads files, so each one is easy to check on its own.
"""

STATUSES = ("paid", "pending", "refunded", "cancelled")


def paid_rows(valid_rows):
    """Return only the rows whose status is paid: revenue comes from these."""
    return [row for row in valid_rows if row["status"] == "paid"]


def paid_revenue(valid_rows):
    """Total revenue of paid rows, rounded to 2 decimals."""
    return round(sum(row["line_total"] for row in paid_rows(valid_rows)), 2)


def average_paid_order(valid_rows):
    """Mean paid order value, or 0.0 when nothing was paid."""
    rows = paid_rows(valid_rows)
    if not rows:
        return 0.0
    return round(sum(row["line_total"] for row in rows) / len(rows), 2)


def largest_paid_order(valid_rows):
    """Return (transaction_id, line_total) of the largest paid order."""
    rows = paid_rows(valid_rows)
    if not rows:
        return ("", 0.0)
    best = max(rows, key=lambda row: row["line_total"])
    return (best["transaction_id"], round(best["line_total"], 2))


def top_customer(valid_rows):
    """Return (customer, revenue) of the customer with the most paid revenue."""
    totals = {}
    for row in paid_rows(valid_rows):
        totals[row["customer"]] = totals.get(row["customer"], 0.0) + row["line_total"]
    if not totals:
        return ("", 0.0)
    name = max(totals, key=lambda key: (totals[key], key))
    return (name, round(totals[name], 2))


def distinct_customers(valid_rows):
    """Number of different customers among the valid rows."""
    return len({row["customer"] for row in valid_rows})


def counts_by_status(valid_rows):
    """Count of valid rows per status, every status present as a key."""
    counts = {status: 0 for status in STATUSES}
    for row in valid_rows:
        counts[row["status"]] = counts.get(row["status"], 0) + 1
    return counts


def revenue_by_key(valid_rows, key):
    """Paid revenue grouped by one field, returned in alphabetical key order."""
    totals = {}
    for row in paid_rows(valid_rows):
        group = row[key][:7] if key == "date" else row[key]
        totals[group] = totals.get(group, 0.0) + row["line_total"]
    return {group: round(totals[group], 2) for group in sorted(totals)}
