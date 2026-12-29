from datetime import timedelta

from django.db import transaction
from django.db.models import Count, Q
from django.utils import timezone

from .models import Event, PaymentJob, Ticket


OCCUPIED = (Ticket.Status.PENDING, Ticket.Status.CONFIRMED)


def catalog():
    return Event.objects.filter(status=Event.Status.PUBLISHED).annotate(
        occupied=Count("tickets", filter=Q(tickets__status__in=OCCUPIED)),
    ).order_by("starts_at", "id")


@transaction.atomic
def purchase(event_id, buyer_email, card_number):
    event = Event.objects.select_for_update().filter(id=event_id).first()
    if event is None or event.status != Event.Status.PUBLISHED:
        return None, "event_not_available"
    if event.tickets.filter(status__in=OCCUPIED).count() >= event.capacity:
        return None, "sold_out"

    ticket = Ticket.objects.create(
        event=event, buyer_email=buyer_email, price_cents=event.price_cents,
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
    job = PaymentJob.objects.filter(id=job_id).first()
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
