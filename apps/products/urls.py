from django.urls import path

from . import views

app_name = "products"

urlpatterns = [
    path("", views.home, name="home"),
    path("products/", views.product_list, name="list"),
    path("products/<slug:slug>/", views.product_detail, name="detail"),
    path("compare/<slug:slug>/", views.compare, name="compare"),
    path("category/<slug:slug>/", views.category_view, name="category"),
]
