from django.contrib.auth import get_user_model
from django.urls import reverse

from rest_framework import status
from rest_framework.test import APITestCase
from rest_framework.authtoken.models import Token

User = get_user_model()


class CreateUserViewTests(APITestCase):

    def test_create_user(self):
        response = self.client.post(
            reverse("user:register"),
            {
                "email": "test@example.com",
                "password": "testpassword123"
            }
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(
            User.objects.filter(email="test@example.com").exists()
        )

    def test_create_user_with_existing_email(self):
        User.objects.create_user(
            email="test@example.com",
            password="testpassword123"
        )

        response = self.client.post(
            reverse("user:register"),
            {
                "email": "test@example.com",
                "password": "anotherpassword123"
            }
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)


class CreateTokenViewTests(APITestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            email="test@example.com",
            password="testpassword123"
        )

    def test_create_token(self):
        response = self.client.post(
            reverse("user:token"),
            {
                "email": "test@example.com",
                "password": "testpassword123"
            }
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("token", response.data)

    def test_create_token_with_wrong_password(self):
        response = self.client.post(
            reverse("user:token"),
            {
                "email": "test@example.com",
                "password": "wrongpassword"
            }
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)


class ManageUserViewTests(APITestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            email="test@example.com",
            password="testpassword123"
        )
        self.token = Token.objects.create(user=self.user)

        self.url = reverse("user:manage")

    def test_get_user_profile(self):
        self.client.credentials(
            HTTP_AUTHORIZATION=f"Token {self.token.key}"
        )

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["email"], self.user.email)

    def test_update_user_profile(self):
        self.client.credentials(
            HTTP_AUTHORIZATION=f"Token {self.token.key}"
        )

        response = self.client.patch(
            self.url,
            {"email": "updated@example.com"}
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        self.user.refresh_from_db()
        self.assertEqual(self.user.email, "updated@example.com")

    def test_unauthenticated_user_cannot_get_profile(self):
        response = self.client.get(self.url)

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )

