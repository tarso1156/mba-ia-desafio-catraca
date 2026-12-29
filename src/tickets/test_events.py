from datetime import timedelta

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import Client, TestCase
from django.urls import reverse
from django.utils import timezone

from .management.commands.seed import SEED_USERS
from .models import Event, Ticket
from .services import purchase


class EventManagementTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed", verbosity=0)
        cls.organizer, cls.other_organizer, cls.participant = [
            get_user_model().objects.get(username=email) for email, _, _ in SEED_USERS
        ]
        cls.first_event = Event.objects.create(
            organizer=cls.organizer,
            name="Evento exclusivo da conta A",
            starts_at=timezone.now() + timedelta(days=2),
            venue="Local do evento",
            capacity=2,
            price_cents=1200,
        )

    def setUp(self):
        self.client.force_login(self.organizer)
        self.data = {
            "name": "Show de primavera",
            "starts_at": timezone.localtime(timezone.now() + timedelta(days=7)).strftime("%Y-%m-%dT%H:%M"),
            "venue": "Praça Central",
            "capacity": "2",
            "price": "100,50",
        }
        self.create_url = reverse("event-create")
        self.manage_url = reverse("event-management", args=[self.first_event.id])
        self.publish_url = reverse("event-publish", args=[self.first_event.id])

    def test_creation_edit_and_publication_share_the_event_address(self):
        response = self.client.post(self.create_url, self.data | {"status": "published"})
        event = Event.objects.get(name=self.data["name"])
        address = reverse("event-management", args=[event.id])
        self.assertNotEqual(address, self.manage_url)
        self.assertRedirects(response, address)
        self.assertEqual(event.organizer, self.organizer)
        self.assertEqual(event.status, Event.Status.DRAFT)
        self.assertEqual(event.price_cents, 10050)

        visitor = Client()
        storefront = reverse("storefront")
        catalog = reverse("partner-events")
        headers = {"HTTP_X_API_KEY": settings.PARTNER_API_KEY}
        self.assertNotContains(visitor.get(storefront), event.name)
        self.assertNotIn(str(event.id), {item["id"] for item in visitor.get(catalog, **headers).json()})

        updated = self.data | {"name": "Novo nome", "capacity": "5", "price": "15.25"}
        self.assertRedirects(self.client.post(address, updated), address)
        self.assertRedirects(self.client.post(reverse("event-publish", args=[event.id])), address)
        event.refresh_from_db()
        self.assertEqual(event.status, Event.Status.PUBLISHED)
        self.assertContains(visitor.get(storefront), updated["name"])
        entry = next(item for item in visitor.get(catalog, **headers).json() if item["id"] == str(event.id))
        self.assertEqual((entry["availableSeats"], entry["priceCents"]), (5, 1525))

    def test_invalid_fields_do_not_create_or_modify_an_event(self):
        yesterday = timezone.localtime(timezone.now() - timedelta(days=1)).strftime("%Y-%m-%dT%H:%M")
        invalid_inputs = [
            *[(field, "") for field in self.data],
            ("starts_at", yesterday), ("capacity", "0"), ("capacity", "1.5"),
            ("price", "0"), ("price", "-5"),
        ]
        for field, value in invalid_inputs:
            with self.subTest(field=field, value=value):
                for address in (self.create_url, self.manage_url):
                    response = self.client.post(address, self.data | {field: value})
                    self.assertIn(field, response.context["form"].errors)
        self.first_event.refresh_from_db()
        self.assertEqual(self.first_event.name, "Evento exclusivo da conta A")
        self.assertFalse(Event.objects.filter(name=self.data["name"]).exists())

    def test_non_owners_cannot_list_load_edit_or_publish_anothers_event(self):
        self.client.force_login(self.other_organizer)
        self.assertNotContains(self.client.get(reverse("event-list")), self.first_event.name)
        self.assertEqual(self.client.get(self.manage_url).status_code, 404)
        self.assertEqual(self.client.post(self.manage_url, self.data).status_code, 404)
        self.assertEqual(self.client.post(self.publish_url).status_code, 404)

        self.client.force_login(self.participant)
        self.assertEqual(self.client.get(self.manage_url).status_code, 403)
        self.assertEqual(self.client.post(self.manage_url, self.data).status_code, 403)
        self.assertEqual(self.client.post(self.publish_url).status_code, 403)

        self.client.logout()
        self.assertEqual(self.client.get(self.manage_url).status_code, 302)
        self.assertEqual(self.client.post(self.manage_url, self.data).status_code, 302)
        self.assertEqual(self.client.post(self.publish_url).status_code, 302)

        self.first_event.refresh_from_db()
        self.assertEqual(self.first_event.status, Event.Status.DRAFT)
        self.assertEqual(self.first_event.name, "Evento exclusivo da conta A")

    def test_capacity_cannot_go_below_occupancy_and_prices_apply_to_new_sales(self):
        self.client.post(self.publish_url)
        first, _ = purchase(self.first_event.id, "one@example.com", "4000000000000001")
        first.status = Ticket.Status.CONFIRMED
        first.save(update_fields=["status"])
        second, _ = purchase(self.first_event.id, "two@example.com", "4000000000000001")

        invalid = self.client.post(self.manage_url, self.data | {"capacity": "1"})
        self.assertIn("capacity", invalid.context["form"].errors)
        self.first_event.refresh_from_db()
        self.assertEqual((self.first_event.capacity, self.first_event.price_cents), (2, 1200))

        self.assertRedirects(
            self.client.post(self.manage_url, self.data | {"capacity": "3"}), self.manage_url,
        )
        third, _ = purchase(self.first_event.id, "three@example.com", "4000000000000001")
        self.assertEqual(third.price_cents, 10050)
        first.refresh_from_db()
        second.refresh_from_db()
        self.assertEqual((first.price_cents, second.price_cents), (1200, 1200))

    def test_cancelled_event_cannot_be_edited_or_published(self):
        Event.objects.filter(id=self.first_event.id).update(status=Event.Status.CANCELLED)
        self.assertNotContains(self.client.get(self.manage_url), "Salvar alterações")
        self.assertNotContains(self.client.get(self.manage_url), "Publicar evento")
        self.assertEqual(self.client.post(self.manage_url, self.data).status_code, 409)
        self.assertEqual(self.client.post(self.publish_url).status_code, 409)
        self.first_event.refresh_from_db()
        self.assertEqual(self.first_event.status, Event.Status.CANCELLED)
