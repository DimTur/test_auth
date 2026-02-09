from django.test import TestCase
from rest_framework import status
from rest_framework.test import APIClient

from authentication.models import UserSession
from authentication.services import create_session
from users.models import User

PROFILE_URL = "/api/users/me/"


class ProfileViewTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            email="user@example.com",
            password="testpass123",
            first_name="John",
            last_name="Doe",
            phone="+1234567890",
        )

    def test_get_profile_unauthenticated(self):
        response = self.client.get(PROFILE_URL)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_get_profile_success(self):
        self.client.force_authenticate(user=self.user)
        response = self.client.get(PROFILE_URL)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        data = response.data["data"]
        self.assertEqual(data["id"], self.user.pk)
        self.assertEqual(data["email"], "user@example.com")
        self.assertEqual(data["first_name"], "John")
        self.assertEqual(data["last_name"], "Doe")
        self.assertEqual(data["phone"], "+1234567890")
        self.assertFalse(data["email_verified"])
        self.assertIn("created_at", data)

    def test_get_profile_excludes_sensitive_fields(self):
        self.client.force_authenticate(user=self.user)
        response = self.client.get(PROFILE_URL)

        data = response.data["data"]
        for field in ("password", "is_staff", "is_superuser"):
            self.assertNotIn(field, data)

    def test_patch_first_name(self):
        self.client.force_authenticate(user=self.user)
        response = self.client.patch(PROFILE_URL, {"first_name": "Jane"}, format="json")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.user.refresh_from_db()
        self.assertEqual(self.user.first_name, "Jane")
        self.assertEqual(response.data["data"]["first_name"], "Jane")

    def test_patch_phone(self):
        self.client.force_authenticate(user=self.user)
        response = self.client.patch(PROFILE_URL, {"phone": "+9876543210"}, format="json")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.user.refresh_from_db()
        self.assertEqual(self.user.phone, "+9876543210")

    def test_patch_email_ignored(self):
        self.client.force_authenticate(user=self.user)
        response = self.client.patch(PROFILE_URL, {"email": "hacked@example.com"}, format="json")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.user.refresh_from_db()
        self.assertEqual(self.user.email, "user@example.com")

    def test_patch_invalid_phone(self):
        self.client.force_authenticate(user=self.user)
        response = self.client.patch(PROFILE_URL, {"phone": "not-a-phone"}, format="json")

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_patch_empty_body(self):
        self.client.force_authenticate(user=self.user)
        response = self.client.patch(PROFILE_URL, {}, format="json")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.user.refresh_from_db()
        self.assertEqual(self.user.first_name, "John")

    def test_patch_extra_fields_ignored(self):
        self.client.force_authenticate(user=self.user)
        response = self.client.patch(
            PROFILE_URL,
            {"email": "hacked@example.com", "is_staff": True, "first_name": "Updated"},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.user.refresh_from_db()
        self.assertEqual(self.user.email, "user@example.com")
        self.assertFalse(self.user.is_staff)
        self.assertEqual(self.user.first_name, "Updated")

    def test_delete_soft_deletes(self):
        self.client.force_authenticate(user=self.user)
        response = self.client.delete(PROFILE_URL)

        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.user.refresh_from_db()
        self.assertTrue(self.user.is_deleted)
        self.assertIsNotNone(self.user.deleted_at)

    def test_delete_revokes_sessions(self):
        create_session(self.user, ip_address="127.0.0.1", user_agent="test")
        create_session(self.user, ip_address="127.0.0.1", user_agent="test")

        self.client.force_authenticate(user=self.user)
        self.client.delete(PROFILE_URL)

        active = UserSession.objects.filter(user=self.user, is_revoked=False).count()
        self.assertEqual(active, 0)

    def test_put_not_allowed(self):
        self.client.force_authenticate(user=self.user)
        response = self.client.put(PROFILE_URL, {"first_name": "Jane"}, format="json")

        self.assertEqual(response.status_code, status.HTTP_405_METHOD_NOT_ALLOWED)
