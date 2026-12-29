from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from app.models import Genre, Actor, Performance, TheatreHall, Play

User = get_user_model()


class PerformanceViewSetTests(APITestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            email="test@example.com",
            password="testpassword123"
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

        self.hall = TheatreHall.objects.create(
            name="Main Hall",
            rows=10,
            seats_in_row=15
        )

        self.performance = Performance.objects.create(
            play=self.play,
            theatre_hall=self.hall,
            show_time="2027-01-15T18:00:00Z"
        )

    def test_get_performance_list(self):
        response = self.client.get(reverse("theatre-app:performance-list"))

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data["results"]), 1)

    def test_get_performance_detail(self):
        response = self.client.get(
            reverse("theatre-app:performance-detail", args=[self.performance.id])
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_filter_performances_by_play(self):
        response = self.client.get(
            reverse("theatre-app:performance-list"),
            {"play": self.play.id}
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data["results"]), 1)

    def test_filter_performances_by_hall(self):
        response = self.client.get(
            reverse("theatre-app:performance-list"),
            {"theatre_hall": self.hall.id}
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data["results"]), 1)
