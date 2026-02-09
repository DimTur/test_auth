from django.urls import path

from . import views

app_name = "property"

urlpatterns = [
    path("", views.property_list_view, name="list"),
    path("<str:pk>/", views.property_detail_view, name="detail"),
]
