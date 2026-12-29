from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from io import StringIO
from threading import Barrier

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.db import connections
from django.test import Client, TestCase, TransactionTestCase
from django.urls import reverse
from django.utils import timezone

from .management.commands.seed import DEMO_EVENT_ID, SEED_USERS
from .models import Event, Ticket


class CheckInTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed", stdout=StringIO())
        cls.organizer, cls.other_organizer, cls.participant = [
            get_user_model().objects.get(username=email) for email, _, _ in SEED_USERS
        ]
        cls.event = Event.objects.get(pk=DEMO_EVENT_ID)
        cls.other_event = Event.objects.create(
            organizer=cls.other_organizer, name="Outro evento",
            starts_at=timezone.now() + timedelta(days=5), venue="Salão",
            capacity=5, price_cents=1000, status=Event.Status.PUBLISHED,
        )

    def setUp(self):
        self.client.force_login(self.organizer)
        self.address = reverse("event-management", args=[self.event.id])

    def check_in(self, code):
        return self.client.post(self.address, {"action": "check-in", "code": code})

    def test_confirmed_tickets_from_both_channels_keep_payment_status(self):
        for source, participant in [
            (Ticket.Source.PARTNER, None),
            (Ticket.Source.STOREFRONT, self.participant),
        ]:
            with self.subTest(source=source):
                ticket = self.event.tickets.create(
                    buyer_email=self.participant.email, price_cents=1000,
                    status=Ticket.Status.CONFIRMED, source=source, participant=participant,
                )
                self.assertContains(self.check_in(ticket.code), "Entrada liberada")
                response = self.client.get(
                    reverse("partner-ticket", args=[ticket.id]),
                    HTTP_X_API_KEY=settings.PARTNER_API_KEY,
                )
                self.assertEqual(response.json()["status"], "confirmed")
                self.assertIs(response.json()["checkedIn"], True)
                self.assertContains(self.check_in(ticket.code), "Ingresso já utilizado")

    def test_validation_order_including_cancelled_event(self):
        other_ticket = self.other_event.tickets.create(buyer_email="p@example.com", price_cents=1000)
        pending = self.event.tickets.create(buyer_email="p@example.com", price_cents=1000)
        used = self.event.tickets.create(
            buyer_email="p@example.com", price_cents=1000,
            status=Ticket.Status.CONFIRMED, checked_in=True,
        )
        self.assertContains(self.client.get(self.address), "Código do ingresso")
        self.assertContains(self.check_in(pending.code), "Ingresso não confirmado")
        self.assertContains(self.check_in(used.code), "Ingresso já utilizado")
        self.assertContains(self.check_in(other_ticket.code), "Ingresso inválido para este evento")
        self.assertContains(self.check_in("ZZZZZZZZ"), "Ingresso inválido para este evento")

        self.event.status = Event.Status.CANCELLED
        self.event.save(update_fields=["status"])
        pending.status = Ticket.Status.CANCELLED
        pending.save(update_fields=["status"])
        used.status = Ticket.Status.REFUNDED
        used.save(update_fields=["status"])
        self.assertContains(self.client.get(self.address), "Código do ingresso")
        for code in (other_ticket.code, "ZZZZZZZZ", "", "\x00"):
            self.assertContains(self.check_in(code), "Ingresso inválido para este evento")
        for code in (pending.code, used.code):
            self.assertContains(self.check_in(code), "Evento cancelado")
        pending.refresh_from_db()
        used.refresh_from_db()
        self.assertFalse(pending.checked_in)
        self.assertTrue(used.checked_in)

    def test_management_rejects_unauthorized_check_in(self):
        ticket = self.event.tickets.create(
            buyer_email="p@example.com", price_cents=1000, status=Ticket.Status.CONFIRMED,
        )
        self.client.force_login(self.other_organizer)
        self.assertEqual(self.check_in(ticket.code).status_code, 404)
        self.client.force_login(self.participant)
        self.assertEqual(self.check_in(ticket.code).status_code, 403)
        self.client.logout()
        self.assertEqual(self.check_in(ticket.code).status_code, 302)
        ticket.refresh_from_db()
        self.assertFalse(ticket.checked_in)


class ConcurrentCheckInTests(TransactionTestCase):
    def test_only_one_operator_can_use_a_ticket(self):
        call_command("seed", stdout=StringIO())
        event = Event.objects.get(pk=DEMO_EVENT_ID)
        organizer = event.organizer
        ticket = event.tickets.create(
            buyer_email="p@example.com", price_cents=1000, status=Ticket.Status.CONFIRMED,
        )
        address = reverse("event-management", args=[event.id])
        start = Barrier(2, timeout=15)

        def enter(_):
            try:
                client = Client()
                client.force_login(organizer)
                start.wait()
                response = client.post(address, {"action": "check-in", "code": ticket.code})
                page = response.content.decode()
                return tuple(
                    message for message in ("Entrada liberada", "Ingresso já utilizado")
                    if message in page
                )
            finally:
                connections.close_all()

        with ThreadPoolExecutor(max_workers=2) as workers:
            self.assertEqual(Counter(workers.map(enter, range(2))), {
                ("Entrada liberada",): 1,
                ("Ingresso já utilizado",): 1,
            })
        ticket.refresh_from_db()
        self.assertTrue(ticket.checked_in)
        self.assertEqual(ticket.status, Ticket.Status.CONFIRMED)
