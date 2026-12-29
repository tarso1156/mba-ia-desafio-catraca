from django.contrib.auth.views import LoginView, LogoutView
from django.urls import path

from tickets import accounts, cancellation, checkout, events, views


urlpatterns = [
    path("", views.storefront, name="storefront"),
    path("cadastro/", accounts.signup, name="signup"),
    path("entrar/", LoginView.as_view(
        authentication_form=accounts.EmailLoginForm,
        template_name="tickets/login.html",
        redirect_authenticated_user=True,
    ), name="login"),
    path("sair/", LogoutView.as_view(), name="logout"),
    path("eventos/<uuid:event_id>/comprar/", checkout.buy_ticket, name="ticket-buy"),
    path("meus-ingressos/", checkout.my_tickets, name="my-tickets"),
    path("gestao/", events.event_list, name="event-list"),
    path("gestao/novo/", events.event_create, name="event-create"),
    path("gestao/<uuid:event_id>/", events.event_management, name="event-management"),
    path("gestao/<uuid:event_id>/publicar/", events.event_publish, name="event-publish"),
    path("gestao/<uuid:event_id>/cancelar/", cancellation.event_cancel, name="event-cancel"),
    path("api/partner/events", views.partner_events, name="partner-events"),
    path("api/partner/events/<str:event_id>/purchases", views.partner_purchase, name="partner-purchase"),
    path("api/partner/tickets/<str:ticket_id>", views.partner_ticket, name="partner-ticket"),
]
