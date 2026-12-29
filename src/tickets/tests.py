from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from io import StringIO
from threading import Barrier

from django.conf import settings
from django.contrib.auth import authenticate, get_user_model
from django.core.management import call_command
from django.db import connections
from django.test import Client, TestCase, TransactionTestCase
from django.utils import timezone

from .management.commands.seed import DEMO_EVENT_ID, SEED_USERS
from .models import Event, PaymentJob, Ticket
from .services import process_due_payments


EVENTS_URL = "/api/partner/events"
BUYER = {"buyerEmail": "comprador@example.com", "cardNumber": "4000000000000001"}


def partner_client():
    return Client(headers={"X-Api-Key": settings.PARTNER_API_KEY})


class HarnessTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed", stdout=StringIO())

    def test_seed_reexecutes_and_preserves_accounts_and_event(self):
        user_model = get_user_model()
        before = list(user_model.objects.order_by("username").values_list("id", "password"))
        starts_at = Event.objects.get(id=DEMO_EVENT_ID).starts_at

        call_command("seed", stdout=StringIO())

        self.assertEqual(len(before), 3)
        self.assertEqual(list(user_model.objects.order_by("username").values_list("id", "password")), before)
        self.assertEqual(Event.objects.count(), 1)
        self.assertEqual(Event.objects.get(id=DEMO_EVENT_ID).starts_at, starts_at)
        for email, _, role in SEED_USERS:
            user = authenticate(username=email, password=settings.SEED_PASSWORD)
            self.assertIsNotNone(user)
            self.assertTrue(user.groups.filter(name=role).exists())

    def test_public_storefront_serves_seed_event_and_design_styles(self):
        response = self.client.get("/")
        self.assertContains(response, "Jazz no Porão")
        self.assertContains(response, "/static/catraca/design-system.css")

    def test_default_gateway_confirms_a_sale_without_external_credentials(self):
        client = partner_client()
        response = client.post(f"{EVENTS_URL}/{DEMO_EVENT_ID}/purchases", BUYER, content_type="application/json")
        self.assertEqual(response.status_code, 202)
        self.assertEqual(response.json()["status"], "pending")
        ticket_id = response.json()["ticketId"]
        self.assertEqual(client.get(EVENTS_URL).json()[0]["availableSeats"], 99)

        process_due_payments()
        self.assertEqual(Ticket.objects.get(id=ticket_id).status, "pending")
        PaymentJob.objects.filter(ticket_id=ticket_id).update(due_at=timezone.now())
        process_due_payments()
        process_due_payments()

        self.assertEqual(client.get(f"/api/partner/tickets/{ticket_id}").json()["status"], "confirmed")
        self.assertEqual(client.get(EVENTS_URL).json()[0]["availableSeats"], 99)
        self.assertFalse(PaymentJob.objects.exists())

    def test_gateway_decline_releases_a_seat(self):
        client = partner_client()
        buyer = {**BUYER, "cardNumber": "4000000000000002"}
        response = client.post(f"{EVENTS_URL}/{DEMO_EVENT_ID}/purchases", buyer, content_type="application/json")
        self.assertEqual(response.status_code, 202)
        ticket_id = response.json()["ticketId"]
        PaymentJob.objects.filter(ticket_id=ticket_id).update(due_at=timezone.now())
        process_due_payments()
        self.assertEqual(client.get(f"/api/partner/tickets/{ticket_id}").json()["status"], "declined")
        self.assertEqual(client.get(EVENTS_URL).json()[0]["availableSeats"], 100)

    def test_partner_errors_follow_contract_order(self):
        url = f"{EVENTS_URL}/inexistente/purchases"
        for key_header in ({}, {"X-Api-Key": "incorreta"}):
            client = Client(headers=key_header)
            self.assertEqual(client.get(EVENTS_URL).json(), {"error": "unauthorized"})
            self.assertEqual(client.post(url).status_code, 401)
            self.assertEqual(client.get("/api/partner/tickets/inexistente").status_code, 401)

        client = partner_client()
        invalid = client.post(url, {}, content_type="application/json")
        unavailable = client.post(url, BUYER, content_type="application/json")
        self.assertEqual((invalid.status_code, invalid.json()), (422, {"error": "invalid_request"}))
        self.assertEqual((unavailable.status_code, unavailable.json()), (404, {"error": "event_not_available"}))


class CapacityTests(TransactionTestCase):
    def test_two_rounds_of_thirty_purchases_never_oversell_five_seats(self):
        organizer = get_user_model().objects.create_user(username="organizador")
        for round_number in range(2):
            event = Event.objects.create(
                organizer=organizer, name=f"Rodada {round_number + 1}",
                starts_at=timezone.now() + timedelta(days=5), venue="Salão",
                capacity=5, price_cents=1000, status=Event.Status.PUBLISHED,
            )
            start = Barrier(30, timeout=15)

            def buy(index):
                try:
                    start.wait()
                    buyer = {**BUYER, "buyerEmail": f"carga{index}@example.com"}
                    return partner_client().post(
                        f"{EVENTS_URL}/{event.id}/purchases", buyer, content_type="application/json",
                    ).status_code
                finally:
                    connections.close_all()

            with ThreadPoolExecutor(max_workers=30) as workers:
                self.assertEqual(Counter(workers.map(buy, range(30))), {202: 5, 409: 25})
            self.assertEqual(event.tickets.count(), 5)
