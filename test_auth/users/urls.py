from django.urls import path

from users import views

app_name = "users"

urlpatterns = [
    path("me/", views.profile_view, name="profile"),
]
