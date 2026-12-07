from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from app.models import  TheatreHall

User = get_user_model()


class TheatreHallViewSetTests(APITestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            email="test@example.com",
            password="testpassword123"
        )
        self.client.force_authenticate(user=self.user)

        self.hall = TheatreHall.objects.create(
            name="Main Hall",
            rows=10,
            seats_in_row=15
        )

    def test_get_hall_list(self):
        response = self.client.get(reverse("theatre-app:theatrehall-list"))

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data["results"]), 1)

    def test_get_hall_detail(self):
        response = self.client.get(
            reverse("theatre-app:theatrehall-detail", args=[self.hall.id])
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_create_hall(self):
        response = self.client.post(
            reverse("theatre-app:theatrehall-list"),
            {
                "name": "Small Hall",
                "rows": 5,
                "seats_in_row": 10
            }
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(
            TheatreHall.objects.filter(name="Small Hall").exists()
        )