from datetime import datetime
from datetime import timezone as datetime_timezone

import pytest

from races.models import Race
from races.services import (
    calculate_fundraising_allocation_pence,
    calculate_prize_pool_pence,
    is_prediction_open,
)


@pytest.mark.parametrize(
    ("gross_revenue_pence", "prize_cap_pence", "expected_prize_pence"),
    [
        (5_000, 2_500, 1_000),
        (20_000, 2_500, 2_500),
        (20_000, 5_000, 4_000),
        (0, 2_500, 0),
    ],
)
def test_calculate_prize_pool_pence(
    gross_revenue_pence: int, prize_cap_pence: int, expected_prize_pence: int
) -> None:
    assert calculate_prize_pool_pence(gross_revenue_pence, prize_cap_pence) == (
        expected_prize_pence
    )


@pytest.mark.parametrize(
    ("gross_revenue_pence", "prize_cap_pence", "expected_fundraising_pence"),
    [
        (5_000, 2_500, 4_000),
        (20_000, 2_500, 17_500),
    ],
)
def test_fundraising_allocation(
    gross_revenue_pence: int,
    prize_cap_pence: int,
    expected_fundraising_pence: int,
) -> None:
    assert calculate_fundraising_allocation_pence(
        gross_revenue_pence, prize_cap_pence
    ) == expected_fundraising_pence


@pytest.mark.parametrize(
    ("gross_revenue_pence", "prize_cap_pence"),
    [(-1, 2_500), (1_000, -1)],
)
def test_prize_calculation_rejects_negative_amounts(
    gross_revenue_pence: int, prize_cap_pence: int
) -> None:
    with pytest.raises(ValueError):
        calculate_prize_pool_pence(gross_revenue_pence, prize_cap_pence)


def test_prize_calculation_rejects_non_integer_amounts() -> None:
    with pytest.raises(TypeError):
        calculate_prize_pool_pence(1.5, 2_500)


def test_prediction_is_open_before_cutoff() -> None:
    race = Race(
        status=Race.Status.OPEN,
        closes_at=datetime(2027, 1, 1, 12, 0, tzinfo=datetime_timezone.utc),
    )
    at = datetime(2027, 1, 1, 11, 59, tzinfo=datetime_timezone.utc)

    assert is_prediction_open(race, at=at)


def test_prediction_is_closed_at_cutoff() -> None:
    cutoff = datetime(2027, 1, 1, 12, 0, tzinfo=datetime_timezone.utc)
    race = Race(status=Race.Status.OPEN, closes_at=cutoff)

    assert not is_prediction_open(race, at=cutoff)


def test_prediction_is_closed_when_race_is_not_open() -> None:
    race = Race(
        status=Race.Status.DRAFT,
        closes_at=datetime(2027, 1, 1, 12, 0, tzinfo=datetime_timezone.utc),
    )

    assert not is_prediction_open(
        race,
        at=datetime(2027, 1, 1, 11, 0, tzinfo=datetime_timezone.utc),
    )
