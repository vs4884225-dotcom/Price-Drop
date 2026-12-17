from django.urls import path

from . import views

app_name = "tracker"

urlpatterns = [
    path("alerts/", views.my_alerts, name="alerts"),
    path("history/<slug:slug>/", views.price_history, name="history"),
    path("alert/<slug:slug>/set/", views.set_alert, name="set_alert"),
    path("alert/<slug:slug>/remove/", views.remove_alert, name="remove_alert"),
]
