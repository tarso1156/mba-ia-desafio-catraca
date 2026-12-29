from datetime import timedelta
from io import StringIO
from unittest.mock import patch

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import Client, TestCase
from django.urls import reverse
from django.utils import timezone

from .management.commands.seed import DEMO_EVENT_ID, SEED_USERS
from .models import Event, Ticket
from .services import available_seats, process_due_payments


class CancellationTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed", stdout=StringIO())
        cls.event = Event.objects.get(pk=DEMO_EVENT_ID)
        users = get_user_model().objects
        cls.other_organizer = users.get(username=SEED_USERS[1][0])
        cls.participant = users.get(username=SEED_USERS[2][0])

    def setUp(self):
        self.client.force_login(self.event.organizer)
        self.storefront = Client()
        self.storefront.force_login(self.participant)
        self.partner = Client(headers={"X-Api-Key": settings.PARTNER_API_KEY})
        self.management = self.event_url("event-management")
        self.cancellation = self.event_url("event-cancel")

    def event_url(self, name):
        return reverse(name, args=[self.event.id])

    def partner_purchase(self, suffix):
        return self.partner.post(
            self.event_url("partner-purchase"),
            {"buyerEmail": self.participant.email, "cardNumber": f"400000000000{suffix}"},
            content_type="application/json",
        )

    def test_only_owner_can_cancel_published_event(self):
        self.assertContains(self.client.get(self.management), self.cancellation)
        self.assertEqual(self.client.get(self.cancellation).status_code, 405)
        self.assertEqual(self.storefront.post(self.cancellation).status_code, 403)
        other = Client()
        other.force_login(self.other_organizer)
        self.assertEqual(other.post(self.cancellation).status_code, 404)

        self.event.refresh_from_db()
        self.assertEqual(self.event.status, Event.Status.PUBLISHED)
        self.event.status = Event.Status.DRAFT
        self.event.save(update_fields=["status"])
        self.assertNotContains(self.client.get(self.management), self.cancellation)
        self.assertEqual(self.client.post(self.cancellation).status_code, 409)
        self.event.refresh_from_db()
        self.assertEqual(self.event.status, Event.Status.DRAFT)

    def test_cancelled_event_leaves_catalog_and_blocks_purchase_edit_and_publish(self):
        events_url = reverse("partner-events")
        storefront_url = reverse("storefront")
        self.assertContains(self.storefront.get(storefront_url), self.event.name)
        self.assertIn(str(self.event.id), [event["id"] for event in self.partner.get(events_url).json()])

        self.assertRedirects(self.client.post(self.cancellation), self.management)
        self.assertNotContains(self.client.get(self.management), "Editar evento")
        self.assertNotContains(self.client.get(self.management), self.cancellation)
        self.assertNotContains(self.storefront.get(storefront_url), self.event.name)
        self.assertNotIn(str(self.event.id), [event["id"] for event in self.partner.get(events_url).json()])
        buy = self.storefront.post(self.event_url("ticket-buy"), {"card_number": "4000000000000001"})
        self.assertEqual(buy.status_code, 404)
        buy = self.partner_purchase("0001")
        self.assertEqual(buy.status_code, 404)
        self.assertEqual(buy.json(), {"error": "event_not_available"})
        self.assertEqual(self.client.post(self.management).status_code, 409)
        self.assertEqual(self.client.post(self.event_url("event-publish")).status_code, 409)
        self.event.refresh_from_db()
        self.assertEqual(self.event.status, Event.Status.CANCELLED)
        self.assertEqual(available_seats(self.event), 0)

    def test_cancel_changes_tickets_from_both_channels_and_resists_late_payments(self):
        before = timezone.now()
        expected = {}
        with patch("tickets.services.timezone.now", return_value=before):
            for suffix in ("0001", "0003"):
                response = self.storefront.post(
                    self.event_url("ticket-buy"), {"card_number": f"400000000000{suffix}"},
                )
                self.assertEqual(response.status_code, 302)
                ticket = self.event.tickets.get(source=Ticket.Source.STOREFRONT, id__in=set(
                    self.event.tickets.values_list("id", flat=True)
                ) - expected.keys())
                expected[ticket.id] = Ticket.Status.REFUNDED if suffix == "0001" else Ticket.Status.CANCELLED

            for suffix in ("0001", "0004", "0002"):
                response = self.partner_purchase(suffix)
                self.assertEqual(response.status_code, 202)
                ticket = self.event.tickets.get(id=response.json()["ticketId"])
                expected[ticket.id] = {
                    "0001": Ticket.Status.REFUNDED,
                    "0004": Ticket.Status.CANCELLED,
                    "0002": Ticket.Status.DECLINED,
                }[suffix]

        with patch("tickets.services.timezone.now", return_value=before + timedelta(seconds=4)):
            process_due_payments()
        self.assertEqual(self.event.tickets.filter(status=Ticket.Status.CONFIRMED).count(), 2)
        self.assertEqual(self.event.tickets.filter(status=Ticket.Status.PENDING).count(), 2)
        checked_in = self.event.tickets.get(source=Ticket.Source.STOREFRONT, status=Ticket.Status.CONFIRMED)
        checked_in.checked_in = True
        checked_in.save(update_fields=["checked_in"])

        self.assertRedirects(self.client.post(self.cancellation), self.management)
        self.assert_ticket_states(expected, checked_in.id)

        with patch("tickets.services.timezone.now", return_value=before + timedelta(seconds=45)):
            process_due_payments()
            self.assertRedirects(self.client.post(self.cancellation), self.management)
        self.assert_ticket_states(expected, checked_in.id)

    def assert_ticket_states(self, expected, checked_in_id):
        for ticket_id, status in expected.items():
            with self.subTest(ticket_id=ticket_id):
                response = self.partner.get(reverse("partner-ticket", args=[ticket_id]))
                self.assertEqual(response.status_code, 200)
                self.assertEqual(response.json()["status"], status)
                self.assertEqual(response.json()["checkedIn"], ticket_id == checked_in_id)
