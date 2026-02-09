from django.urls import path

from . import views

urlpatterns = [
    path("roles/", views.role_list_view, name="admin-role-list"),
    path("users/", views.admin_user_list_view, name="admin-user-list"),
    path("users/<str:pk>/roles/", views.admin_user_roles_view, name="admin-user-roles"),
]
