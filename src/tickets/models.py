from uuid import uuid4

from django.conf import settings
from django.db import models


def ticket_code():
    return uuid4().hex.upper()


class Event(models.Model):
    class Status(models.TextChoices):
        DRAFT = "draft", "rascunho"
        PUBLISHED = "published", "publicado"
        CANCELLED = "cancelled", "cancelado"

    id = models.UUIDField(primary_key=True, default=uuid4, editable=False)
    organizer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    name = models.CharField(max_length=200)
    starts_at = models.DateTimeField()
    venue = models.CharField(max_length=200)
    capacity = models.PositiveIntegerField()
    price_cents = models.PositiveIntegerField()
    status = models.CharField(max_length=9, choices=Status, default=Status.DRAFT)

    class Meta:
        constraints = [
            models.CheckConstraint(condition=models.Q(capacity__gte=1), name="event_capacity_positive"),
            models.CheckConstraint(condition=models.Q(price_cents__gte=1), name="event_price_positive"),
        ]


class Ticket(models.Model):
    class Source(models.TextChoices):
        PARTNER = "partner", "parceiro"
        STOREFRONT = "storefront", "vitrine"

    class Status(models.TextChoices):
        PENDING = "pending", "pendente"
        CONFIRMED = "confirmed", "confirmado"
        DECLINED = "declined", "recusado"
        CANCELLED = "cancelled", "cancelado"
        REFUNDED = "refunded", "estornado"

    id = models.UUIDField(primary_key=True, default=uuid4, editable=False)
    code = models.CharField(max_length=32, unique=True, default=ticket_code, editable=False)
    event = models.ForeignKey(Event, on_delete=models.PROTECT, related_name="tickets")
    buyer_email = models.EmailField()
    source = models.CharField(max_length=10, choices=Source, default=Source.PARTNER)
    participant = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, null=True, blank=True,
        related_name="purchased_tickets",
    )
    price_cents = models.PositiveIntegerField()
    status = models.CharField(max_length=9, choices=Status, default=Status.PENDING)
    checked_in = models.BooleanField(default=False)

    class Meta:
        indexes = [models.Index(fields=["event", "status"], name="ticket_event_status_idx")]
        constraints = [
            models.CheckConstraint(
                condition=(
                    models.Q(source="partner", participant__isnull=True)
                    | models.Q(source="storefront", participant__isnull=False)
                ),
                name="ticket_source_matches_participant",
            ),
        ]


class PaymentJob(models.Model):
    ticket = models.OneToOneField(Ticket, on_delete=models.CASCADE)
    due_at = models.DateTimeField(db_index=True)
    approved = models.BooleanField()
