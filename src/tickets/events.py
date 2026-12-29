from decimal import Decimal
from functools import wraps

from django import forms
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_GET, require_http_methods, require_POST

from .accounts import ORGANIZER, account_role
from .checkin import ENTRY_ALLOWED, register_check_in
from .dashboard import event_metrics
from .models import Event
from .services import occupied_seats


class EventForm(forms.Form):
    name = forms.CharField(
        label="Nome", max_length=200,
        widget=forms.TextInput(attrs={"class": "input"}),
    )
    starts_at = forms.DateTimeField(
        label="Data e hora de início",
        widget=forms.DateTimeInput(
            format="%Y-%m-%dT%H:%M:%S",
            attrs={"class": "input", "type": "datetime-local", "step": "1"},
        ),
    )
    venue = forms.CharField(
        label="Local", max_length=200,
        widget=forms.TextInput(attrs={"class": "input"}),
    )
    capacity = forms.IntegerField(
        label="Lotação", min_value=1, max_value=2_147_483_647,
        widget=forms.NumberInput(attrs={"class": "input", "step": "1"}),
    )
    price = forms.DecimalField(
        label="Preço (R$)", min_value=Decimal("0.01"), max_value=Decimal("21474836.47"),
        decimal_places=2, localize=True,
        widget=forms.TextInput(attrs={"class": "input", "inputmode": "decimal"}),
    )

    def clean_starts_at(self):
        starts_at = self.cleaned_data["starts_at"]
        if starts_at <= timezone.now():
            raise forms.ValidationError("A data de início precisa estar no futuro.")
        return starts_at

    @classmethod
    def for_event(cls, event):
        return cls(initial={
            "name": event.name,
            "starts_at": event.starts_at,
            "venue": event.venue,
            "capacity": event.capacity,
            "price": Decimal(event.price_cents).scaleb(-2),
        })

    def apply(self, event):
        event.name = self.cleaned_data["name"]
        event.starts_at = self.cleaned_data["starts_at"]
        event.venue = self.cleaned_data["venue"]
        event.capacity = self.cleaned_data["capacity"]
        event.price_cents = int(self.cleaned_data["price"] * 100)
        event.save()


def organizer_required(view):
    @login_required
    @wraps(view)
    def authorized(request, *args, **kwargs):
        if account_role(request.user) != ORGANIZER:
            raise PermissionDenied
        return view(request, *args, **kwargs)
    return authorized


def owned_event(user, event_id, *, lock=False):
    events = Event.objects.filter(organizer=user)
    if lock:
        events = events.select_for_update()
    return get_object_or_404(events, id=event_id)


def render_management(request, event, *, form=None, error=None, checkin_message=None, status=200):
    return render(request, "tickets/event_management.html", {
        "event": event,
        "metrics": event_metrics(event),
        "form": form,
        "error": error,
        "checkin_message": checkin_message,
        "checkin_allowed": checkin_message == ENTRY_ALLOWED,
        "price": Decimal(event.price_cents).scaleb(-2),
    }, status=status)


@organizer_required
@require_GET
def event_list(request):
    events = Event.objects.filter(organizer=request.user).order_by("starts_at", "id")
    return render(request, "tickets/event_list.html", {"events": events})


@organizer_required
@require_http_methods(["GET", "POST"])
def event_create(request):
    form = EventForm(request.POST if request.method == "POST" else None)
    if form.is_valid():
        event = Event(organizer=request.user)
        form.apply(event)
        return redirect("event-management", event_id=event.id)
    return render(request, "tickets/event_create.html", {"form": form})


@organizer_required
@require_http_methods(["GET", "POST"])
def event_management(request, event_id):
    checkin_message = None
    if request.method == "POST":
        if request.POST.get("action") != "check-in":
            return edit_event(request, event_id)
        with transaction.atomic():
            event = owned_event(request.user, event_id, lock=True)
            checkin_message = register_check_in(event, request.POST.get("code", ""))
    else:
        event = owned_event(request.user, event_id)
    form = None if event.status == Event.Status.CANCELLED else EventForm.for_event(event)
    return render_management(request, event, form=form, checkin_message=checkin_message)


@transaction.atomic
def edit_event(request, event_id):
    event = owned_event(request.user, event_id, lock=True)
    if event.status == Event.Status.CANCELLED:
        return render_management(request, event, error="Evento cancelado", status=409)

    form = EventForm(request.POST)
    if form.is_valid():
        occupied = occupied_seats(event)
        if form.cleaned_data["capacity"] >= occupied:
            form.apply(event)
            return redirect("event-management", event_id=event.id)
        form.add_error("capacity", "A lotação não pode ficar abaixo das vagas ocupadas.")
    return render_management(request, event, form=form)


@organizer_required
@require_POST
@transaction.atomic
def event_publish(request, event_id):
    event = owned_event(request.user, event_id, lock=True)
    if event.status == Event.Status.CANCELLED:
        return render_management(request, event, error="Evento cancelado", status=409)
    if event.status == Event.Status.DRAFT:
        event.status = Event.Status.PUBLISHED
        event.save(update_fields=["status"])
    return redirect("event-management", event_id=event.id)
