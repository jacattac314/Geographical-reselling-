"""Bundle valuation: estimates resale value of a bundle."""
from typing import List
from decimal import Decimal

CATEGORY_MULTIPLIERS = {
    "furniture": 1.25,
    "seating": 1.25,
    "tables": 1.25,
    "beds": 1.20,
    "storage": 1.20,
    "electronics": 1.15,
    "phones": 1.15,
    "computers": 1.15,
    "audio": 1.20,
    "tvs": 1.10,
    "clothing": 1.30,
    "toys": 1.20,
    "appliances": 1.15,
    "sports": 1.20,
    "books": 1.40,
    "tools": 1.25,
    "default": 1.20,
}


def get_multiplier(category_name: str) -> float:
    if not category_name:
        return CATEGORY_MULTIPLIERS["default"]
    return CATEGORY_MULTIPLIERS.get(category_name.lower(), CATEGORY_MULTIPLIERS["default"])


def estimate_bundle_value(prices: List[float], category_name: str = "") -> dict:
    """
    Estimate the resale value of a bundle.

    Returns:
        {individual_total, estimated_bundle_value, profit_margin}
    """
    valid_prices = [p for p in prices if p and p > 0]
    if not valid_prices:
        return {"individual_total": 0.0, "estimated_bundle_value": 0.0, "profit_margin": 0.0}

    individual_total = sum(valid_prices)
    multiplier = get_multiplier(category_name)
    estimated_value = round(individual_total * multiplier, 2)
    profit_margin = round(estimated_value - individual_total, 2)

    return {
        "individual_total": round(individual_total, 2),
        "estimated_bundle_value": estimated_value,
        "profit_margin": profit_margin,
    }
