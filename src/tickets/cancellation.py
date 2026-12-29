from django.db import transaction
from django.shortcuts import redirect
from django.views.decorators.http import require_POST

from .events import organizer_required, owned_event, render_management
from .models import Event, Ticket


@organizer_required
@require_POST
@transaction.atomic
def event_cancel(request, event_id):
    event = owned_event(request.user, event_id, lock=True)
    if event.status == Event.Status.DRAFT:
        return render_management(
            request, event, error="Publique o evento antes de cancelar.", status=409,
        )

    if event.status == Event.Status.PUBLISHED:
        event.status = Event.Status.CANCELLED
        event.save(update_fields=["status"])
        event.tickets.filter(status=Ticket.Status.CONFIRMED).update(
            status=Ticket.Status.REFUNDED,
        )
        event.tickets.filter(status=Ticket.Status.PENDING).update(
            status=Ticket.Status.CANCELLED,
        )

    return redirect("event-management", event_id=event.id)
