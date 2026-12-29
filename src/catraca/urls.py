from django.urls import path

from tickets import views


urlpatterns = [
    path("", views.storefront, name="storefront"),
    path("api/partner/events", views.partner_events, name="partner-events"),
    path("api/partner/events/<str:event_id>/purchases", views.partner_purchase, name="partner-purchase"),
    path("api/partner/tickets/<str:ticket_id>", views.partner_ticket, name="partner-ticket"),
]
