from .models import Event, Ticket


ENTRY_ALLOWED = "Entrada liberada"


def register_check_in(event, code):
    """Evaluate the entry with the event already locked in the transaction."""
    if "\x00" in code:
        return "Ingresso inválido para este evento"
    ticket = event.tickets.select_for_update().filter(code=code).first()
    if ticket is None:
        return "Ingresso inválido para este evento"
    if event.status == Event.Status.CANCELLED:
        return "Evento cancelado"
    if ticket.status != Ticket.Status.CONFIRMED:
        return "Ingresso não confirmado"
    if ticket.checked_in:
        return "Ingresso já utilizado"

    ticket.checked_in = True
    ticket.save(update_fields=["checked_in"])
    return ENTRY_ALLOWED
