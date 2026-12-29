from decimal import Decimal

from django.db.models import Count, Q, Sum

from .models import Event, Ticket
from .services import OCCUPIED, available_seats


def event_metrics(event):
    # A lotação, o estado e os ingressos vêm da mesma leitura do PostgreSQL.
    confirmed = Q(tickets__status=Ticket.Status.CONFIRMED)
    snapshot = Event.objects.only("capacity", "status").annotate(
        confirmed=Count("tickets", filter=confirmed),
        pending=Count("tickets", filter=Q(tickets__status=Ticket.Status.PENDING)),
        checkins=Count("tickets", filter=confirmed & Q(tickets__checked_in=True)),
        occupied=Count("tickets", filter=Q(tickets__status__in=OCCUPIED)),
        revenue_cents=Sum("tickets__price_cents", filter=confirmed, default=0),
        refunded=Count("tickets", filter=Q(tickets__status=Ticket.Status.REFUNDED)),
    ).get(pk=event.pk)
    return {
        "confirmed": snapshot.confirmed,
        "pending": snapshot.pending,
        "checkins": snapshot.checkins,
        "available": available_seats(snapshot, snapshot.occupied),
        "revenue": Decimal(snapshot.revenue_cents).scaleb(-2),
        "refunded": snapshot.refunded,
    }
