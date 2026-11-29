import pytest

from analytics.allocation import allocate_budget


def test_allocation_conserves_budget_and_respects_equity_floor():
    rows = [
        {"district": "Dhaka", "cases": 90},
        {"district": "Chattogram", "cases": 10},
    ]

    result = allocate_budget(rows, budget=1000, equity_floor=0.2)

    assert sum(result.values()) == 1000
    assert result["Dhaka"] >= 100
    assert result["Chattogram"] >= 100
    assert result["Dhaka"] > result["Chattogram"]


def test_allocation_is_deterministic_for_equal_remainders():
    rows = [
        {"district": "B", "cases": 1},
        {"district": "A", "cases": 1},
        {"district": "C", "cases": 1},
    ]

    first = allocate_budget(rows, budget=10, equity_floor=0)
    second = allocate_budget(rows, budget=10, equity_floor=0)

    assert first == second
    assert first == {"A": 4, "B": 3, "C": 3}


def test_zero_case_burden_uses_equal_weights():
    rows = [
        {"district": "Dhaka", "cases": 0},
        {"district": "Chattogram", "cases": -4},
    ]

    result = allocate_budget(rows, budget=101, equity_floor=0.1)

    assert result == {"Chattogram": 51, "Dhaka": 50}
    assert sum(result.values()) == 101


def test_empty_data_returns_empty_allocation():
    assert allocate_budget([], budget=100, equity_floor=0.05) == {}


@pytest.mark.parametrize(
    ("budget", "equity_floor"),
    [(-1, 0.05), (10, -0.1), (10, 1.1), (10, True), (10.5, 0.5)],
)
def test_invalid_allocation_arguments_are_rejected(budget, equity_floor):
    with pytest.raises(ValueError):
        allocate_budget([{"district": "Dhaka", "cases": 2}], budget, equity_floor)
