"""Business logic services for race predictions, prize pools, and Stripe fulfillment."""

from datetime import datetime

from django.utils import timezone

from races.models import PRIZE_SHARE_BPS, Race


def calculate_prize_pool_pence(gross_revenue_pence: int, prize_cap_pence: int) -> int:
    """Return 20% of gross revenue, capped at the configured amount."""
    if (
        isinstance(gross_revenue_pence, bool)
        or not isinstance(gross_revenue_pence, int)
        or isinstance(prize_cap_pence, bool)
        or not isinstance(prize_cap_pence, int)
    ):
        raise TypeError("Revenue and prize cap must be integer pence.")
    if gross_revenue_pence < 0 or prize_cap_pence < 0:
        raise ValueError("Revenue and prize cap must be non-negative integer pence.")

    uncapped_prize_pence = gross_revenue_pence * PRIZE_SHARE_BPS // 10_000
    return min(uncapped_prize_pence, prize_cap_pence)


def calculate_fundraising_allocation_pence(
    gross_revenue_pence: int, prize_cap_pence: int
) -> int:
    """Return gross revenue remaining after the capped prize pool allocation."""
    return gross_revenue_pence - calculate_prize_pool_pence(
        gross_revenue_pence, prize_cap_pence
    )


def is_prediction_open(race: Race, at: datetime | None = None) -> bool:
    """Return whether a race accepts predictions at the given time."""
    current_time = at if at is not None else timezone.now()
    return race.status == Race.Status.OPEN and current_time < race.closes_at
