from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from app.models import Genre, Actor, Play

User = get_user_model()

class PlayViewSetTests(APITestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            email="test@example.com",
            password="testpassword123"
        )
        self.admin = User.objects.create_superuser(
            email="admin@example.com",
            password="adminpassword123"
        )

        self.client.force_authenticate(user=self.user)

        self.genre = Genre.objects.create(name="Drama")
        self.actor = Actor.objects.create(
            first_name="John",
            last_name="Smith"
        )

        self.play = Play.objects.create(
            title="Hamlet",
            description="A tragedy"
        )

        self.play.genres.add(self.genre)
        self.play.actors.add(self.actor)

    def test_get_play_list(self):
        response = self.client.get(reverse("theatre-app:play-list"))

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data["results"]), 1)

    def test_get_play_detail(self):
        response = self.client.get(
            reverse("theatre-app:play-detail", args=[self.play.id])
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_filter_plays_by_actor(self):
        response = self.client.get(
            reverse("theatre-app:play-list"),
            {"actors": self.actor.id}
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data["results"]), 1)

    def test_filter_plays_by_genre(self):
        response = self.client.get(
            reverse("theatre-app:play-list"),
            {"genres": self.genre.id}
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data["results"]), 1)

    def test_regular_user_cannot_create_play(self):
        response = self.client.post(
            reverse("theatre-app:play-list"),
            {
                "title": "Macbeth",
                "description": "A tragedy"
            }
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN
        )

    def test_admin_can_create_play(self):
        self.client.force_authenticate(user=self.admin)

        response = self.client.post(
            reverse("theatre-app:play-list"),
            {
                "title": "Macbeth",
                "description": "A tragedy",
                "genres": [self.genre.id],
                "actors": [self.actor.id]
            }
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
