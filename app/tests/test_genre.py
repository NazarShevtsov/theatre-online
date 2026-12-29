from django.contrib.auth import get_user_model
from django.urls import reverse

from rest_framework import status
from rest_framework.test import APITestCase

from app.models import Genre

User = get_user_model()

class GenreViewSetTests(APITestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            email="test@example.com",
            password="testpassword123"
        )
        self.client.force_authenticate(user=self.user)

        self.genre = Genre.objects.create(name="Drama")

    def test_get_genre_list(self):
        response = self.client.get(reverse("theatre-app:genre-list"))

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data["results"]), 1)

    def test_get_genre_detail(self):
        response = self.client.get(
            reverse("theatre-app:genre-detail", args=[self.genre.id])
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["name"], self.genre.name)

    def test_create_genre(self):
        response = self.client.post(
            reverse("theatre-app:genre-list"),
            {"name": "Comedy"}
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(Genre.objects.filter(name="Comedy").exists())