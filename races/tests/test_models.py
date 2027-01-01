from datetime import datetime
from datetime import timezone as datetime_timezone

import pytest
from django.db import IntegrityError

from races.models import Order, Race, StripeEvent, Ticket


@pytest.mark.django_db
def test_race_order_ticket_and_stripe_event_are_persisted() -> None:
    race = Race.objects.create(
        slug="island-games-5000m",
        title="Island Games 5000m",
        distance_label="5,000m",
        starts_at=datetime(2027, 7, 1, 12, 0, tzinfo=datetime_timezone.utc),
        closes_at=datetime(2027, 7, 1, 11, 45, tzinfo=datetime_timezone.utc),
        status=Race.Status.OPEN,
    )
    order = Order.objects.create(
        race=race,
        supporter_name="Supporter",
        supporter_email="supporter@example.com",
        ticket_count=1,
        amount_total_pence=250,
        stripe_session_id="cs_test_123",
    )
    ticket = Ticket.objects.create(
        race=race,
        order=order,
        predicted_time_ms=1_200_000,
    )
    event = StripeEvent.objects.create(id="evt_test_123", type="checkout.session.completed")

    assert ticket.order.race == race
    assert StripeEvent.objects.get(pk=event.pk).type == "checkout.session.completed"


@pytest.mark.django_db
def test_race_enforces_fixed_ticket_price() -> None:
    race = Race(
        slug="invalid-ticket-price",
        title="Invalid Ticket Price",
        distance_label="5,000m",
        starts_at=datetime(2027, 7, 1, 12, 0, tzinfo=datetime_timezone.utc),
        closes_at=datetime(2027, 7, 1, 11, 45, tzinfo=datetime_timezone.utc),
        ticket_price_pence=300,
    )

    with pytest.raises(IntegrityError):
        race.save()


@pytest.mark.django_db
def test_race_enforces_fixed_prize_share() -> None:
    race = Race(
        slug="invalid-prize-share",
        title="Invalid Prize Share",
        distance_label="5,000m",
        starts_at=datetime(2027, 7, 1, 12, 0, tzinfo=datetime_timezone.utc),
        closes_at=datetime(2027, 7, 1, 11, 45, tzinfo=datetime_timezone.utc),
        prize_share_bps=2_500,
    )

    with pytest.raises(IntegrityError):
        race.save()
