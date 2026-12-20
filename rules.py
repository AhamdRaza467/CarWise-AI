"""Buyer calculations use whole rupees and the original eligible listings."""

import re
from numbers import Integral

PAGE_SIZE = 10
THRESHOLD_PERCENT = 5
FILTERS = ("brand", "model", "fuel_type", "transmission", "engine_cc")


def whole_number(value, message):
    """Accept digits and correctly grouped thousands, including pasted prices."""
    if isinstance(value, str):
        text = value.strip()
        if re.fullmatch(r"[0-9]{1,18}|[0-9]{1,3}(,[0-9]{3}){1,5}", text):
            return int(text.replace(",", ""))
    elif isinstance(value, Integral) and not isinstance(value, bool) and value >= 0:
        return int(value)
    raise ValueError(message)


def positive_pkr(value):
    message = "Enter a positive whole amount in PKR."
    amount = whole_number(value, message)
    if amount == 0:
        raise ValueError(message)
    return amount


def evaluate_deal(estimate, demand):
    estimate = positive_pkr(estimate)
    demand = positive_pkr(demand)
    gap = demand - estimate
    # Compare integers first. Rounding a percentage can hide a one-rupee difference.
    if gap * 100 < -THRESHOLD_PERCENT * estimate:
        status = "Below estimate"
    elif gap * 100 > THRESHOLD_PERCENT * estimate:
        status = "Above estimate"
    else:
        status = "Near estimate"
    return {
        "demand_pkr": demand,
        "gap_pkr": gap,
        "gap_percent": round(gap * 100 / estimate, 2),
        "status": status,
    }


def find_cars(cars, budget, **filters):
    """Filter before sorting. Equal sort keys retain the input CSV order."""
    matches = cars.price_pkr <= positive_pkr(budget)
    for field, value in filters.items():
        if field not in FILTERS:
            raise ValueError("Unknown listing filter.")
        if value is not None:
            matches &= cars[field] == value
    return cars.loc[matches].sort_values(
        ["price_pkr", "mileage_km", "year", "brand", "model"],
        ascending=[False, True, False, True, True], kind="stable",
    )


def listing_page(matches, page):
    """Pages start at one, including an empty first page for no matches."""
    pages = max(1, (len(matches) + PAGE_SIZE - 1) // PAGE_SIZE)
    if not isinstance(page, int) or isinstance(page, bool) or not 1 <= page <= pages:
        raise ValueError("Choose an available page.")
    start = (page - 1) * PAGE_SIZE
    return matches.iloc[start:start + PAGE_SIZE], pages


def compare_prices(estimate_a, estimate_b, demand_a=None, demand_b=None):
    """Rank only signed gaps at the displayed precision. Either demand can be absent."""
    price_a, price_b = positive_pkr(estimate_a), positive_pkr(estimate_b)
    gap_a = evaluate_deal(price_a, demand_a) if demand_a is not None else None
    gap_b = evaluate_deal(price_b, demand_b) if demand_b is not None else None
    lower = None
    if gap_a and gap_b:
        a, b = gap_a["gap_percent"], gap_b["gap_percent"]
        if a == b:
            lower = "Tie"
        else:
            lower = "A" if a < b else "B"
    return {"difference_pkr": abs(price_a - price_b), "lower_gap": lower,
            "A": gap_a, "B": gap_b}
