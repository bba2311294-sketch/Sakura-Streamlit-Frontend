import math
from models import SERVICE_PACKAGES, PROMO_CODES


def validate_inputs(quote_id, client_name, client_email, budget_text, promo_code=""):
    errors = []

    if quote_id.strip() == "":
        errors.append("Quote ID cannot be empty.")
    elif not quote_id.upper().startswith("SQ-"):
        errors.append("Quote ID should start with SQ- (example: SQ-041).")

    if client_name.strip() == "":
        errors.append("Client Name cannot be empty.")

    if "@" not in client_email or "." not in client_email:
        errors.append("Please enter a valid email address.")

    try:
        budget = float(budget_text)
        if not math.isfinite(budget) or budget < 0:
            errors.append("Budget must be 0 or more.")
    except ValueError:
        errors.append("Budget must be a number (example: 50000).")

    if promo_code.strip() and promo_code.strip().upper() not in PROMO_CODES:
        errors.append("That promo code is not valid.")

    return errors


def get_package(code):
    try:
        return SERVICE_PACKAGES[code.strip().upper()]
    except KeyError:
        raise ValueError(f"Unknown package code: {code}")
