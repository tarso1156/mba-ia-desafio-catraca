from datetime import timedelta

from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from tickets.models import Event


DEMO_EVENT_ID = "b698c9b3-2da1-4b16-b9fb-dafa08799f87"
SEED_USERS = (
    ("organizador-a@catraca.test", "Organizador A", "organizer"),
    ("organizador-b@catraca.test", "Organizador B", "organizer"),
    ("participante@catraca.test", "Participante", "participant"),
)


class Command(BaseCommand):
    help = "Carrega as três contas locais e o evento de demonstração do gateway."

    @transaction.atomic
    def handle(self, *args, **options):
        user_model = get_user_model()
        for email, name, role in SEED_USERS:
            group, _ = Group.objects.get_or_create(name=role)
            user, created = user_model.objects.get_or_create(
                username=email, defaults={"email": email, "first_name": name},
            )
            if created:
                user.set_password(settings.SEED_PASSWORD)
                user.save(update_fields=["password"])
            user.groups.add(group)

        organizer = user_model.objects.get(username=SEED_USERS[0][0])
        Event.objects.get_or_create(id=DEMO_EVENT_ID, defaults={
            "organizer": organizer,
            "name": "Jazz no Porão",
            "starts_at": timezone.now() + timedelta(days=30),
            "venue": "Bar do Porão",
            "capacity": 100,
            "price_cents": 10000,
            "status": Event.Status.PUBLISHED,
        })
        self.stdout.write("Seed local concluída.")
