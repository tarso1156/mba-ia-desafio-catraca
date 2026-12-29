import json
from decimal import Decimal
from functools import wraps
from uuid import UUID

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import validate_email
from django.http import JsonResponse
from django.shortcuts import render
from django.utils.crypto import constant_time_compare
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_GET, require_POST

from .models import Ticket
from .services import available_seats, catalog, purchase, valid_card_number


@require_GET
def storefront(request):
    events = [
        {"id": event.id, "name": event.name, "starts_at": event.starts_at, "venue": event.venue,
         "price": Decimal(event.price_cents) / 100, "sold_out": available_seats(event, event.occupied) <= 0}
        for event in catalog()
    ]
    return render(request, "tickets/storefront.html", {"events": events})


def api_error(error, status):
    return JsonResponse({"error": error}, status=status)


def partner_required(view):
    @wraps(view)
    def authorized(request, *args, **kwargs):
        key = request.headers.get("X-Api-Key", "")
        if not key or not constant_time_compare(key, settings.PARTNER_API_KEY):
            return api_error("unauthorized", 401)
        return view(request, *args, **kwargs)
    return authorized


@partner_required
@require_GET
def partner_events(request):
    events = [
        {"id": str(event.id), "name": event.name, "startsAt": event.starts_at.isoformat(),
         "priceCents": event.price_cents, "availableSeats": available_seats(event, event.occupied)}
        for event in catalog()
    ]
    return JsonResponse(events, safe=False)


def purchase_fields(request):
    if request.content_type != "application/json":
        raise ValueError
    body = json.loads(request.body)
    if not isinstance(body, dict):
        raise ValueError
    email = body.get("buyerEmail")
    card = body.get("cardNumber")
    if not isinstance(email, str) or len(email) > 254:
        raise ValueError
    if not valid_card_number(card):
        raise ValueError
    validate_email(email)
    return email, card


@csrf_exempt
@partner_required
@require_POST
def partner_purchase(request, event_id):
    try:
        email, card = purchase_fields(request)
    except (ValueError, ValidationError):
        return api_error("invalid_request", 422)
    try:
        event_id = UUID(event_id)
    except ValueError:
        return api_error("event_not_available", 404)

    ticket, error = purchase(event_id, email, card)
    if error:
        return api_error(error, 404 if error == "event_not_available" else 409)
    return JsonResponse({"ticketId": str(ticket.id), "code": ticket.code, "status": ticket.status}, status=202)


@partner_required
@require_GET
def partner_ticket(request, ticket_id):
    try:
        ticket = Ticket.objects.get(id=UUID(ticket_id))
    except (ValueError, Ticket.DoesNotExist):
        return api_error("ticket_not_found", 404)
    return JsonResponse({
        "ticketId": str(ticket.id), "code": ticket.code, "eventId": str(ticket.event_id),
        "status": ticket.status, "checkedIn": ticket.checked_in,
    })
