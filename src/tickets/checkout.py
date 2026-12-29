from decimal import Decimal
from functools import wraps

from django import forms
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.debug import sensitive_post_parameters
from django.views.decorators.http import require_GET, require_http_methods

from .accounts import PARTICIPANT, account_role
from .models import Ticket
from .services import CARD_NUMBER, available_seats, catalog, purchase


class CheckoutForm(forms.Form):
    card_number = forms.RegexField(
        label="Número do cartão",
        regex=CARD_NUMBER,
        strip=False,
        max_length=16,
        error_messages={"invalid": "Informe um cartão com 16 dígitos."},
        widget=forms.PasswordInput(attrs={
            "class": "input", "inputmode": "numeric", "autocomplete": "off",
        }),
    )


def participant_required(view):
    @login_required
    @wraps(view)
    def authorized(request, *args, **kwargs):
        if account_role(request.user) != PARTICIPANT:
            raise PermissionDenied
        return view(request, *args, **kwargs)
    return authorized


@participant_required
@sensitive_post_parameters("card_number")
@require_http_methods(["GET", "POST"])
def buy_ticket(request, event_id):
    event = get_object_or_404(catalog(), id=event_id)
    form = CheckoutForm(request.POST if request.method == "POST" else None)
    error = None
    sold_out = available_seats(event, event.occupied) <= 0
    status = 200
    if form.is_valid():
        _, error = purchase(
            event.id, request.user.email, form.cleaned_data["card_number"], participant=request.user,
        )
        if error is None:
            return redirect("my-tickets")
        sold_out = error == "sold_out"
        status = 409 if sold_out else 404

    return render(request, "tickets/checkout.html", {
        "event": event,
        "price": Decimal(event.price_cents).scaleb(-2),
        "form": form,
        "sold_out": sold_out,
        "unavailable": error == "event_not_available",
    }, status=status)


@participant_required
@require_GET
def my_tickets(request):
    tickets = Ticket.objects.filter(participant=request.user).select_related("event").order_by(
        "event__starts_at", "event_id", "id",
    )
    return render(request, "tickets/my_tickets.html", {"tickets": tickets})
