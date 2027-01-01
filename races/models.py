"""Database models for races, orders, tickets, and Stripe webhook events."""

import uuid

from django.db import models
from django.db.models import Q

PRIZE_SHARE_BPS = 2_000


class Race(models.Model):
    """A fundraising race with a capped prediction prize pool."""

    class Status(models.TextChoices):
        DRAFT = "draft", "Draft"
        OPEN = "open", "Open"
        CLOSED = "closed", "Closed"
        COMPLETED = "completed", "Completed"
        CANCELLED = "cancelled", "Cancelled"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    slug = models.SlugField(max_length=100, unique=True)
    title = models.CharField(max_length=200)
    distance_label = models.CharField(max_length=100)
    race_url = models.URLField(blank=True)
    starts_at = models.DateTimeField()
    closes_at = models.DateTimeField()
    ticket_price_pence = models.PositiveIntegerField(default=250)
    prize_cap_pence = models.PositiveIntegerField(
        choices=[(2_500, "£25.00"), (5_000, "£50.00")],
        default=2_500,
    )
    prize_share_bps = models.PositiveSmallIntegerField(default=PRIZE_SHARE_BPS)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.DRAFT)
    actual_time_ms = models.PositiveBigIntegerField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=Q(closes_at__lte=models.F("starts_at")),
                name="race_closes_before_start",
            ),
            models.CheckConstraint(
                condition=Q(ticket_price_pence=250),
                name="race_ticket_price_fixed",
            ),
            models.CheckConstraint(
                condition=Q(prize_cap_pence__in=[2_500, 5_000]),
                name="race_prize_cap_valid",
            ),
            models.CheckConstraint(
                condition=Q(prize_share_bps=PRIZE_SHARE_BPS),
                name="race_prize_share_fixed",
            ),
        ]

    def __str__(self) -> str:
        return self.title


class Order(models.Model):
    """A pending or fulfilled Stripe checkout for one race."""

    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        PAID = "paid", "Paid"
        EXPIRED = "expired", "Expired"
        REFUNDED = "refunded", "Refunded"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    race = models.ForeignKey(Race, on_delete=models.PROTECT, related_name="orders")
    supporter_name = models.CharField(max_length=200)
    supporter_email = models.EmailField()
    cheer_message = models.TextField(blank=True)
    ticket_count = models.PositiveIntegerField()
    amount_total_pence = models.PositiveIntegerField()
    stripe_session_id = models.CharField(max_length=255, unique=True)
    stripe_payment_intent_id = models.CharField(max_length=255, blank=True, null=True)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.PENDING)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=Q(ticket_count__gt=0),
                name="order_ticket_count_positive",
            ),
            models.CheckConstraint(
                condition=Q(amount_total_pence__gt=0),
                name="order_amount_positive",
            ),
        ]

    def __str__(self) -> str:
        return f"Order {self.id}"


class Ticket(models.Model):
    """A single predicted race time belonging to a checkout order."""

    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        CONFIRMED = "confirmed", "Confirmed"
        CANCELLED = "cancelled", "Cancelled"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    order = models.ForeignKey(Order, on_delete=models.PROTECT, related_name="tickets")
    race = models.ForeignKey(Race, on_delete=models.PROTECT, related_name="tickets")
    predicted_time_ms = models.PositiveBigIntegerField()
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.PENDING)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        return f"Ticket {self.id}"


class StripeEvent(models.Model):
    """A processed Stripe webhook event, keyed by its unique event ID."""

    id = models.CharField(max_length=255, primary_key=True)
    type = models.CharField(max_length=255)
    processed_at = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        return self.id
