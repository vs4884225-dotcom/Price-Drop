from django.urls import path

from . import views

app_name = "cart"

urlpatterns = [
    path("", views.cart_view, name="view"),
    path("add/<slug:slug>/", views.add_to_cart, name="add"),
    path("update/<int:pk>/", views.update_cart, name="update"),
    path("remove/<int:pk>/", views.remove_from_cart, name="remove"),
    path("clear/", views.clear_cart, name="clear"),
]
