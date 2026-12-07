from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from app.models import Reservation

User = get_user_model()


class ReservationViewSetTests(APITestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            email="test@example.com",
            password="testpassword123"
        )
        self.other_user = User.objects.create_user(
            email="other@example.com",
            password="testpassword123"
        )

        self.client.force_authenticate(user=self.user)

        self.reservation = Reservation.objects.create(user=self.user)

        self.other_reservation = Reservation.objects.create(
            user=self.other_user
        )

    def test_get_reservation_list(self):
        response = self.client.get(reverse("theatre-app:reservation-list"))

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 1)

    def test_user_cannot_get_other_reservation(self):
        response = self.client.get(
            reverse(
                "theatre-app:reservation-detail",
                args=[self.other_reservation.id]
            )
        )

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_reservation_pagination(self):
        for _ in range(5):
            Reservation.objects.create(user=self.user)

        response = self.client.get(reverse("theatre-app:reservation-list"))

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data["results"]), 3)
        self.assertEqual(response.data["count"], 6)
