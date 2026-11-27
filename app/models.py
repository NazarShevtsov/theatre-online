from django.contrib.auth.models import User
from django.db import models
from django.db.models.constraints import UniqueConstraint
from rest_framework.exceptions import ValidationError


class Genre(models.Model):
    name = models.CharField(unique=True, max_length=100)

    def __str__(self) -> str:
        return self.name


class Actor(models.Model):
    first_name = models.CharField(null=False, blank=False, max_length=100)
    last_name = models.CharField(null=False, blank=False, max_length=255)

    def __str__(self) -> str:
        return f"{self.first_name} {self.last_name}"



class Play(models.Model):
    title = models.CharField(max_length=200, unique=True)
    description = models.CharField(max_length=255)
    actors = models.ManyToManyField(Actor, related_name="plays")
    genres = models.ManyToManyField(Genre, related_name="plays")

    def __str__(self) -> str:
        return self.title


class TheatreHall(models.Model):
    name = models.CharField(unique=True, max_length=100)
    rows = models.IntegerField()
    seats_in_row = models.IntegerField()

    def __str__(self) -> str:
        return self.name


class Performance(models.Model):
    play = models.ForeignKey(Play, on_delete=models.CASCADE, related_name="performances")
    theatre_hall = models.ForeignKey(TheatreHall, on_delete=models.CASCADE, related_name="performances")
    show_time = models.DateTimeField()

    def __str__(self) -> str:
        return f"{self.play} at {self.show_time} in {self.theatre_hall}"


class Reservation(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE)

    def __str__(self) -> str:
        return f"Created a reservation by {self.user} at {self.created_at}"


class Ticket(models.Model):
    row = models.IntegerField()
    seat = models.IntegerField()
    performance = models.ForeignKey(Performance, on_delete=models.CASCADE, related_name="tickets")
    reservation = models.ForeignKey(Reservation, on_delete=models.CASCADE, related_name="tickets")

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["row", "seat", "performance"],
                name="unique_seat_per_performance"
            )
        ]

    @staticmethod
    def validate_seat(seat: int, num_seats: int, error_raise):
        if not (1 <= seat <= num_seats):
            raise error_raise({
                "seat": f"Seat must be in range [1, {num_seats}]"
            })

    @staticmethod
    def validate_row(row: int, num_rows: int, error_raise):
        if not (1 <= row <= num_rows):
            raise error_raise({
                "row": f"Row must be in range [1, {num_rows}]"
            })

    def clean(self) -> None:
        Ticket.validate_seat(
            self.seat, self.performance.theatre_hall.seats_in_row, ValidationError
        )
        Ticket.validate_row(
            self.row, self.performance.theatre_hall.rows, ValidationError
        )