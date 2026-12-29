from time import sleep

from django.core.management.base import BaseCommand

from tickets.services import process_due_payments


class Command(BaseCommand):
    help = "Processa os pagamentos simulados que já atingiram o horário de resposta."

    def handle(self, *args, **options):
        self.stdout.write("Gateway simulado ativo.")
        while True:
            process_due_payments()
            sleep(0.25)
