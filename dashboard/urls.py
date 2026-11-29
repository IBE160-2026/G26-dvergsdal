"""URLs under `/admin/` (Story 3.1, 3.4; FR-46, FR-57, FR-58, AD-10, AD-13, UX-DR34).

`config/urls.py` includes this above the guests' `<str:code>/`, so `/admin/…`
is never read as a link code. The last pattern catches every other admin path
and answers the couple's own 404 for a logged-in admin (and the login redirect
for anyone else), so `/admin/program/` never falls through to a guest page.
"""

from django.urls import path
from django.views.generic import RedirectView

from config.admin_household import household_detail
from dashboard import views
from dashboard.attention import change_attention, handled_attention
from dashboard.consent_registration import register_consent_view
from dashboard.household_edit import add_household, edit_household
from dashboard.link_rotation import rotate_guest_link_view
from dashboard.moves import move_guest_view
from dashboard.payment_messages import edit_payment_message
from dashboard.removals import remove_invitation_view

app_name = "dashboard"

urlpatterns = [
    path("", views.home, name="home"),
    path("oppfolging/", change_attention, name="attention-change"),
    path("oppfolging/haandtert/", handled_attention, name="attention-handled"),
    path("tall/<slug:slug>/", views.count_page, name="count"),
    path("gjester/", views.guests_page, name="guests"),
    path("gjester/ny/", add_household, name="household-add"),
    path("husstand/<int:household_id>/", household_detail, name="household"),
    path("husstand/<int:household_id>/endre/", edit_household, name="household-edit"),
    path("husstand/<int:household_id>/fjern/", remove_invitation_view, name="household-remove"),
    path(
        "husstand/<int:household_id>/gjest/<int:guest_id>/fjern/",
        remove_invitation_view,
        name="guest-remove",
    ),
    path(
        "husstand/<int:household_id>/gjest/<int:guest_id>/flytt/",
        move_guest_view,
        name="guest-move",
    ),
    path(
        "husstand/<int:household_id>/gjest/<int:guest_id>/ny-lenke/",
        rotate_guest_link_view,
        name="guest-link-rotate",
    ),
    path(
        "husstand/<int:household_id>/gjest/<int:guest_id>/samtykke/",
        register_consent_view,
        name="consent-register",
    ),
    path("betalinger/", views.payments_page, name="payments"),
    path(
        "husstand/<int:household_id>/betaling/",
        views.household_payment,
        name="household-payment",
    ),
    path(
        "husstand/<int:household_id>/betaling/melding/",
        edit_payment_message,
        name="payment-message",
    ),
    path("allergier/", views.allergies_page, name="allergies"),
    path("innstillinger/", views.settings_page, name="settings"),
    path("innstillinger/lagret/", views.settings_saved, name="settings-saved"),
    path("logg-inn/", views.login_view, name="login"),
    path("logg-ut/", views.logout_view, name="logout"),
    # No slash: the catch-all would otherwise take these before APPEND_SLASH can act.
    path(
        "logg-inn",
        RedirectView.as_view(pattern_name="dashboard:login", query_string=True, permanent=True),
    ),
    path(
        "logg-ut",
        RedirectView.as_view(pattern_name="dashboard:logout", query_string=True, permanent=True),
    ),
    path("<path:rest>", views.unknown, name="unknown"),
]
