"""Deterministic, budget-conserving illustrative district allocation."""

from collections import defaultdict
from numbers import Real


def allocate_budget(latest_data, budget, equity_floor):
    """Allocate an integer budget by nonnegative case burden plus an equal floor.

    Returns an empty allocation when no district data is available. This is an
    illustrative baseline, not a validated public-health optimization model.
    """
    if isinstance(budget, bool) or not isinstance(budget, int) or budget < 0:
        raise ValueError("Budget must be a nonnegative integer.")
    if (
        isinstance(equity_floor, bool)
        or not isinstance(equity_floor, Real)
        or not 0 <= equity_floor <= 1
    ):
        raise ValueError("Equity floor must be between 0 and 1.")

    by_district = defaultdict(int)
    for row in latest_data:
        district = row.get("district")
        if not isinstance(district, str) or not district.strip():
            continue
        try:
            cases = int(row.get("cases") or 0)
        except (TypeError, ValueError, OverflowError):
            cases = 0
        by_district[district.strip()] += max(cases, 0)

    districts = sorted(by_district)
    if not districts:
        return {}

    district_count = len(districts)
    total_cases = sum(by_district.values())
    weights = by_district if total_cases else {name: 1 for name in districts}
    total_weight = sum(weights.values())

    equity_pool = int(budget * float(equity_floor))
    base, extra = divmod(equity_pool, district_count)
    allocation = {
        district: base + (1 if index < extra else 0)
        for index, district in enumerate(districts)
    }

    remaining = budget - equity_pool
    raw_shares = {
        district: remaining * weights[district] / total_weight
        for district in districts
    }
    for district, share in raw_shares.items():
        allocation[district] += int(share)

    remainder = budget - sum(allocation.values())
    ranked = sorted(
        districts,
        key=lambda district: (
            -(raw_shares[district] - int(raw_shares[district])),
            district,
        ),
    )
    for district in ranked[:remainder]:
        allocation[district] += 1

    return allocation
