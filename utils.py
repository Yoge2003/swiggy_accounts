def format_inr(amount):
    """Format a number as Indian Rupees."""
    if amount is None:
        return "₹0.00"
    try:
        amount = float(amount)
        if amount < 0:
            return f"-₹{abs(amount):,.2f}"
        return f"₹{amount:,.2f}"
    except Exception:
        return "₹0.00"

CATEGORY_LABELS = {
    "swiggy_earnings": "Swiggy Earnings",
    "cod_collected":   "COD Cash Collected",
    "upi_to_swiggy":   "UPI Pay to Swiggy (COD Settlement)",
    "petrol":          "Petrol Expense",
    "home_cash":       "Home Cash Transfer",
    "home_upi":        "Home UPI Transfer",
    "other":           "Other Expense",
}

CATEGORY_COLORS = {
    "swiggy_earnings": "#f97316",
    "cod_collected":   "#22c55e",
    "upi_to_swiggy":   "#f43f5e",
    "petrol":          "#ef4444",
    "home_cash":       "#a855f7",
    "home_upi":        "#3b82f6",
    "other":           "#94a3b8",
}

PAYMENT_MODE_LABELS = {
    "cash": "Cash",
    "upi":  "UPI",
    "bank": "Bank Transfer",
}

INCOME_CATEGORIES  = ["swiggy_earnings", "cod_collected"]
EXPENSE_CATEGORIES = ["upi_to_swiggy", "petrol", "home_cash", "home_upi", "other"]
