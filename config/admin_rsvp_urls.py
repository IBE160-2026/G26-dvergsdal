"""Couple-only routes for the shared answer form (Story 4.4)."""

from django.urls import path

from config import admin_rsvp

app_name = "admin_rsvp"

urlpatterns = [
    path("<int:household_id>/svar/", admin_rsvp.start, name="start"),
    path("<int:household_id>/svar/sum/", admin_rsvp.total, name="total"),
    path("<int:household_id>/svar/<slug:slug>/", admin_rsvp.step, name="step"),
]
