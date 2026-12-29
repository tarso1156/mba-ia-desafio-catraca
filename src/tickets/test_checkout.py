from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from io import StringIO
from threading import Barrier
from unittest.mock import patch

from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.core.management import call_command
from django.db import connections
from django.test import Client, TestCase, TransactionTestCase
from django.urls import reverse
from django.utils import timezone

from .accounts import PARTICIPANT
from .management.commands.seed import DEMO_EVENT_ID, SEED_USERS
from .models import Event, PaymentJob, Ticket
from .services import available_seats, process_due_payments, purchase


class CheckoutTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed", stdout=StringIO())
        cls.participant = get_user_model().objects.get(username=SEED_USERS[2][0])
        cls.event = Event.objects.get(pk=DEMO_EVENT_ID)
        cls.event.capacity = 2
        cls.event.save(update_fields=["capacity"])

    def setUp(self):
        self.client.force_login(self.participant)
        self.checkout_url = reverse("ticket-buy", args=[self.event.id])
        self.tickets_url = reverse("my-tickets")

    def buy(self, suffix):
        return self.client.post(self.checkout_url, {"card_number": f"400000000000{suffix}"})

    def test_rejects_invalid_cards_and_inactive_events(self):
        for invalid in ("1234", "40000000000A0001", "4000000000000001\n", " 4000000000000001"):
            with self.subTest(card=invalid):
                response = self.client.post(self.checkout_url, {"card_number": invalid})
                self.assertIn("card_number", response.context["form"].errors)

        for status in (Event.Status.DRAFT, Event.Status.CANCELLED):
            with self.subTest(status=status):
                Event.objects.filter(pk=self.event.id).update(status=status)
                self.assertEqual(self.buy("0001").status_code, 404)
                _, error = purchase(self.event.id, self.participant.email, "4000000000000001")
                self.assertEqual(error, "event_not_available")

        self.assertFalse(Ticket.objects.exists())
        self.assertFalse(PaymentJob.objects.exists())
        self.event.refresh_from_db()
        self.assertEqual(available_seats(self.event), 0)

    def test_tickets_are_unique_and_scoped_to_the_purchasing_participant(self):
        for suffix in ("0001", "0003"):
            self.assertRedirects(self.buy(suffix), self.tickets_url)
        tickets = list(self.event.tickets.all())
        self.assertEqual(len(tickets), 2)
        self.assertNotEqual(tickets[0].code, tickets[1].code)
        self.assertEqual(available_seats(self.event), 0)
        for ticket in tickets:
            self.assertEqual(ticket.status, Ticket.Status.PENDING)
            self.assertEqual(ticket.source, Ticket.Source.STOREFRONT)
            self.assertEqual(ticket.participant, self.participant)
        self.assertContains(self.client.get(self.tickets_url), self.event.name)
        self.assertContains(self.client.get(self.tickets_url), ">pendente</p>", count=2)

        Event.objects.filter(pk=self.event.id).update(capacity=3)
        partner = Client(headers={"X-Api-Key": settings.PARTNER_API_KEY})
        response = partner.post(
            reverse("partner-purchase", args=[self.event.id]),
            {"buyerEmail": self.participant.email, "cardNumber": "4000000000000001"},
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 202)
        partner_ticket = Ticket.objects.get(pk=response.json()["ticketId"])
        self.assertEqual(partner_ticket.source, Ticket.Source.PARTNER)
        self.assertIsNone(partner_ticket.participant_id)
        self.assertNotContains(self.client.get(self.tickets_url), partner_ticket.code)

        self.client.logout()
        self.assertRedirects(self.client.get(self.tickets_url), f"{reverse('login')}?next={self.tickets_url}")
        self.assertRedirects(self.buy("0001"), f"{reverse('login')}?next={self.checkout_url}")

        organizer = self.event.organizer
        self.client.force_login(organizer)
        self.assertEqual(self.buy("0001").status_code, 403)
        self.assertEqual(self.client.get(self.tickets_url).status_code, 403)

        other = get_user_model().objects.create_user(username="outro@example.com", email="outro@example.com")
        other.groups.add(Group.objects.get(name=PARTICIPANT))
        self.client.force_login(other)
        for ticket in tickets:
            self.assertNotContains(self.client.get(self.tickets_url), ticket.code)

    def test_paid_and_pending_sales_sell_out_until_decline_frees_one_seat(self):
        before = timezone.now()
        with patch("tickets.services.timezone.now", return_value=before):
            self.buy("0001")
            self.buy("0004")
        with patch("tickets.services.timezone.now", return_value=before + timedelta(seconds=5)):
            process_due_payments()
        self.assertSetEqual(
            set(self.event.tickets.values_list("status", flat=True)),
            {Ticket.Status.PENDING, Ticket.Status.CONFIRMED},
        )
        self.assertContains(self.client.get(reverse("storefront")), "Ingressos esgotados")
        self.assertContains(self.buy("0001"), "Ingressos esgotados", status_code=409)
        self.assertEqual(available_seats(self.event), 0)

        with patch("tickets.services.timezone.now", return_value=before + timedelta(seconds=40)):
            process_due_payments()
        self.assertEqual(available_seats(self.event), 1)
        self.assertNotContains(self.client.get(reverse("storefront")), "Ingressos esgotados")

    def test_web_sales_keep_the_price_at_purchase_after_capacity_edit(self):
        self.assertEqual(self.buy("0001").status_code, 302)
        PaymentJob.objects.update(due_at=timezone.now())
        process_due_payments()
        self.assertEqual(self.buy("0003").status_code, 302)

        organizer = Client()
        organizer.force_login(self.event.organizer)
        address = reverse("event-management", args=[self.event.id])
        data = {
            "name": self.event.name,
            "starts_at": timezone.localtime(self.event.starts_at).strftime("%Y-%m-%dT%H:%M"),
            "venue": self.event.venue,
            "price": "150,00",
        }
        rejected = organizer.post(address, data | {"capacity": "1"})
        self.assertIn("capacity", rejected.context["form"].errors)
        self.assertRedirects(organizer.post(address, data | {"capacity": "3"}), address)

        self.assertEqual(self.buy("0001").status_code, 302)
        self.assertEqual(
            Counter(self.event.tickets.values_list("price_cents", flat=True)),
            {10_000: 2, 15_000: 1},
        )

    def test_gateway_deadlines_and_outcomes_for_all_card_suffixes(self):
        Event.objects.filter(pk=self.event.id).update(capacity=5)
        before = timezone.now()
        jobs = {}
        expected = {
            "0001": (3, True), "0002": (3, False), "0003": (35, True), "0004": (35, False), "9927": (3, False),
        }
        for suffix, (seconds, approved) in expected.items():
            with self.subTest(suffix=suffix), patch("tickets.services.timezone.now", return_value=before):
                ticket, error = purchase(self.event.id, self.participant.email, f"400000000000{suffix}")
                self.assertIsNone(error)
                job = PaymentJob.objects.get(ticket=ticket)
                self.assertEqual((job.due_at, job.approved), (before + timedelta(seconds=seconds), approved))
                jobs[suffix] = ticket

        for elapsed in (2, 3, 34, 35):
            with patch("tickets.services.timezone.now", return_value=before + timedelta(seconds=elapsed)):
                process_due_payments()
                for suffix, ticket in jobs.items():
                    seconds, approved = expected[suffix]
                    expected_status = Ticket.Status.PENDING
                    if elapsed >= seconds:
                        expected_status = Ticket.Status.CONFIRMED if approved else Ticket.Status.DECLINED
                    ticket.refresh_from_db()
                    self.assertEqual(ticket.status, expected_status, (suffix, elapsed))
        self.assertFalse(PaymentJob.objects.exists())
        self.event.refresh_from_db()
        self.assertEqual(available_seats(self.event), 3)


class StorefrontCapacityTests(TransactionTestCase):
    def test_concurrent_web_checkouts_never_oversell(self):
        call_command("seed", stdout=StringIO())
        participant = get_user_model().objects.get(username=SEED_USERS[2][0])
        event = Event.objects.get(pk=DEMO_EVENT_ID)
        event.capacity = 2
        event.save(update_fields=["capacity"])
        address = reverse("ticket-buy", args=[event.id])
        start = Barrier(8, timeout=15)

        def buy(_):
            try:
                client = Client()
                client.force_login(participant)
                start.wait()
                return client.post(address, {"card_number": "4000000000000003"}).status_code
            finally:
                connections.close_all()

        with ThreadPoolExecutor(max_workers=8) as workers:
            self.assertEqual(Counter(workers.map(buy, range(8))), {302: 2, 409: 6})
        self.assertEqual(event.tickets.filter(participant=participant, status=Ticket.Status.PENDING).count(), 2)
        self.assertEqual(available_seats(event), 0)
