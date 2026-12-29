from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.sessions.models import Session
from django.core.management import call_command
from django.test import Client, TestCase
from django.urls import reverse

from tickets.accounts import ORGANIZER, PARTICIPANT, account_role
from tickets.management.commands.seed import SEED_USERS


class AccountTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed", verbosity=0)

    def test_public_signup_forces_participant_and_rejects_duplicate_email(self):
        url = reverse("signup")
        data = {
            "name": "Pessoa Teste",
            "email": "Pessoa@Example.com",
            "password": "senha-de-teste",
            "role": ORGANIZER,
        }

        self.assertContains(self.client.get(reverse("storefront")), "Criar conta")
        self.assertRedirects(self.client.post(url, data), reverse("login"))

        user = get_user_model().objects.get(username="pessoa@example.com")
        self.assertEqual(account_role(user), PARTICIPANT)
        self.assertEqual(user.first_name, data["name"])
        self.assertNotEqual(user.password, data["password"])
        self.assertTrue(user.check_password(data["password"]))

        self.assertContains(self.client.post(url, data), "Já existe uma conta com este e-mail.")
        self.assertEqual(get_user_model().objects.filter(email="pessoa@example.com").count(), 1)

        self.client.post(reverse("login"), {
            "username": data["email"],
            "password": data["password"],
        })
        self.assertContains(self.client.get(reverse("storefront")), data["name"])

    def test_seed_sessions_resolve_identity_and_role(self):
        seen_ids = set()
        for email, name, role in SEED_USERS:
            with self.subTest(email=email):
                client = Client()
                response = client.post(reverse("login"), {
                    "username": email.upper(),
                    "password": settings.SEED_PASSWORD,
                })
                self.assertRedirects(response, reverse("storefront"))
                self.assertTrue(response.cookies[settings.SESSION_COOKIE_NAME]["httponly"])

                page = client.get(reverse("storefront"))
                user = page.wsgi_request.user
                self.assertContains(page, name)
                self.assertEqual(account_role(user), role)
                self.assertNotIn(user.pk, seen_ids)
                seen_ids.add(user.pk)

    def test_logout_rejects_get_and_revokes_the_server_session(self):
        url = reverse("logout")
        email = SEED_USERS[2][0]
        self.client.post(reverse("login"), {
            "username": email,
            "password": settings.SEED_PASSWORD,
        })
        session_key = self.client.session.session_key
        self.assertEqual(self.client.get(url).status_code, 405)
        self.assertTrue(Session.objects.filter(session_key=session_key).exists())

        response = self.client.post(url)
        self.assertRedirects(response, reverse("storefront"))
        self.assertEqual(response.cookies[settings.SESSION_COOKIE_NAME]["max-age"], 0)
        self.assertFalse(Session.objects.filter(session_key=session_key).exists())
        self.assertIsNone(account_role(self.client.get(reverse("storefront")).wsgi_request.user))
