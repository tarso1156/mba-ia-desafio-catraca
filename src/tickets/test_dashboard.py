from datetime import timedelta
from decimal import Decimal
from io import StringIO

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import Client, TestCase
from django.urls import reverse
from django.utils import timezone

from .management.commands.seed import DEMO_EVENT_ID, SEED_USERS
from .models import Event, PaymentJob, Ticket
from .services import process_due_payments


class EventDashboardTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed", stdout=StringIO())
        cls.organizer, cls.other_organizer, cls.participant = [
            get_user_model().objects.get(username=email) for email, _, _ in SEED_USERS
        ]
        cls.event = Event.objects.get(pk=DEMO_EVENT_ID)
        cls.event.capacity = 3
        cls.event.save(update_fields=["capacity"])

    def setUp(self):
        self.client.force_login(self.organizer)
        self.management_url = reverse("event-management", args=[self.event.id])
        self.participant_client = Client()
        self.participant_client.force_login(self.participant)

    def assert_metrics(self, confirmed=0, pending=0, checkins=0, available=0, revenue="0.00", refunded=0):
        response = self.client.get(self.management_url)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["metrics"], {
            "confirmed": confirmed,
            "pending": pending,
            "checkins": checkins,
            "available": available,
            "revenue": Decimal(revenue),
            "refunded": refunded,
        })
        return response

    def buy_on_storefront(self, suffix):
        response = self.participant_client.post(reverse("ticket-buy", args=[self.event.id]), {
            "card_number": f"400000000000{suffix}",
        })
        self.assertRedirects(response, reverse("my-tickets"))

    def buy_through_api(self, event_id):
        response = Client(headers={"X-Api-Key": settings.PARTNER_API_KEY}).post(
            reverse("partner-purchase", args=[event_id]),
            {"buyerEmail": "parceiro@example.com", "cardNumber": "4000000000000001"},
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 202)

    def finish_pending_payments(self):
        PaymentJob.objects.update(due_at=timezone.now())
        process_due_payments()

    def test_owner_sees_all_six_metrics_and_other_accounts_see_no_event_data(self):
        page = self.assert_metrics(available=3)
        for label in ("Confirmados", "Pendentes", "Check-ins", "Vagas disponíveis", "Receita", "Estornados"):
            self.assertContains(page, f"<dt>{label}</dt>")

        for actor, status in ((self.other_organizer, 404), (self.participant, 403), (None, 302)):
            with self.subTest(actor=actor):
                client = Client()
                if actor is not None:
                    client.force_login(actor)
                response = client.get(self.management_url)
                self.assertNotContains(response, self.event.name, status_code=status)
                self.assertNotContains(response, "<dt>Receita</dt>", status_code=status)

    def test_sales_from_both_channels_use_purchase_prices_and_are_scoped_to_one_event(self):
        self.buy_on_storefront("0001")
        self.buy_through_api(self.event.id)
        other = Event.objects.create(
            organizer=self.organizer, name="Outro evento do dono", venue="Outro local",
            starts_at=timezone.now() + timedelta(days=1), capacity=10,
            price_cents=99_900, status=Event.Status.PUBLISHED,
        )
        self.buy_through_api(other.id)
        self.finish_pending_payments()
        self.assert_metrics(confirmed=2, available=1, revenue="200.00")

        response = self.client.post(self.management_url, {
            "name": self.event.name,
            "starts_at": self.event.starts_at.isoformat(),
            "venue": self.event.venue,
            "capacity": 3,
            "price": "150,00",
        })
        self.assertRedirects(response, self.management_url)
        self.buy_on_storefront("0003")
        page = self.assert_metrics(confirmed=2, pending=1, revenue="200.00")
        self.assertContains(page, "<dt>Receita</dt><dd>R$ 200,00</dd>")
        self.finish_pending_payments()
        page = self.assert_metrics(confirmed=3, revenue="350.00")
        self.assertContains(page, "<dt>Receita</dt><dd>R$ 350,00</dd>")

    def test_duplicate_checkins_keep_confirmed_and_revenue_unchanged(self):
        self.buy_on_storefront("0001")
        self.finish_pending_payments()
        ticket = self.event.tickets.get()
        self.assert_metrics(confirmed=1, available=2, revenue="100.00")
        params = {"action": "check-in", "code": ticket.code}

        first = self.client.post(self.management_url, params)
        self.assertContains(first, "Entrada liberada")
        self.assert_metrics(confirmed=1, checkins=1, available=2, revenue="100.00")

        second = self.client.post(self.management_url, params)
        self.assertContains(second, "Ingresso já utilizado")
        self.assert_metrics(confirmed=1, checkins=1, available=2, revenue="100.00")

    def test_cancellation_removes_occupied_and_paid_totals_even_after_late_callback(self):
        self.buy_on_storefront("0001")
        self.finish_pending_payments()
        ticket = self.event.tickets.get()
        self.client.post(self.management_url, {"action": "check-in", "code": ticket.code})
        self.buy_on_storefront("0003")
        self.assert_metrics(confirmed=1, pending=1, checkins=1, available=1, revenue="100.00")

        response = self.client.post(reverse("event-cancel", args=[self.event.id]))
        self.assertRedirects(response, self.management_url)
        self.assert_metrics(refunded=1)

        self.finish_pending_payments()
        self.assert_metrics(refunded=1)
        self.assertCountEqual(
            self.event.tickets.values_list("status", flat=True),
            [Ticket.Status.REFUNDED, Ticket.Status.CANCELLED],
        )
