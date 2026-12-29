import re
from datetime import timedelta

from django.db import transaction
from django.db.models import Count, Q
from django.utils import timezone
from django.views.decorators.debug import sensitive_variables

from .models import Event, PaymentJob, Ticket


CARD_NUMBER = re.compile(r"\A[0-9]{16}\Z")
OCCUPIED = (Ticket.Status.PENDING, Ticket.Status.CONFIRMED)


def valid_card_number(card_number):
    return isinstance(card_number, str) and CARD_NUMBER.fullmatch(card_number) is not None


def occupied_seats(event):
    return event.tickets.filter(status__in=OCCUPIED).count()


def available_seats(event, occupied=None):
    if event.status == Event.Status.CANCELLED:
        return 0
    if occupied is None:
        occupied = occupied_seats(event)
    return event.capacity - occupied


def catalog():
    return Event.objects.filter(status=Event.Status.PUBLISHED).annotate(
        occupied=Count("tickets", filter=Q(tickets__status__in=OCCUPIED)),
    ).order_by("starts_at", "id")


@sensitive_variables("card_number")
@transaction.atomic
def purchase(event_id, buyer_email, card_number, *, participant=None):
    if not valid_card_number(card_number):
        return None, "invalid_request"
    event = Event.objects.select_for_update().filter(id=event_id).first()
    if event is None or event.status != Event.Status.PUBLISHED:
        return None, "event_not_available"
    if available_seats(event) <= 0:
        return None, "sold_out"

    ticket = Ticket.objects.create(
        event=event, buyer_email=buyer_email, price_cents=event.price_cents,
        source=Ticket.Source.PARTNER if participant is None else Ticket.Source.STOREFRONT,
        participant=participant,
    )
    suffix = card_number[-4:]
    seconds = 35 if suffix in {"0003", "0004"} else 3
    PaymentJob.objects.create(
        ticket=ticket,
        due_at=timezone.now() + timedelta(seconds=seconds),
        approved=suffix in {"0001", "0003"},
    )
    return ticket, None


@transaction.atomic
def complete_payment(job_id, event_id):
    event = Event.objects.select_for_update().get(id=event_id)
    job = PaymentJob.objects.filter(id=job_id, ticket__event_id=event.id).first()
    if job is None:
        return

    if event.status == Event.Status.PUBLISHED:
        status = Ticket.Status.CONFIRMED if job.approved else Ticket.Status.DECLINED
        Ticket.objects.filter(id=job.ticket_id, status=Ticket.Status.PENDING).update(status=status)
    job.delete()


def process_due_payments():
    jobs = PaymentJob.objects.filter(due_at__lte=timezone.now()).order_by("due_at", "id")
    for job_id, event_id in list(jobs.values_list("id", "ticket__event_id")[:100]):
        complete_payment(job_id, event_id)
