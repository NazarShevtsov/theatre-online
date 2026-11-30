from django.db import transaction
from rest_framework import serializers
from django.contrib.auth.models import User

from app.models import Genre, Actor, Play, TheatreHall, Performance, Reservation, Ticket


class GenreSerializer(serializers.ModelSerializer):
    class Meta:
        model = Genre
        fields = "__all__"


class ActorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Actor
        fields = "__all__"


class PlaySerializer(serializers.ModelSerializer):
    class Meta:
        model = Play
        fields = ("id", "title", "description")


class PlayListSerializer(PlaySerializer):
    genres = GenreSerializer(many=True, read_only=True)
    actors = ActorSerializer(many=True, read_only=True)

    class Meta:
        model = Play
        fields = ("id", "title", "description", "actors", "genres")


class TheatreHallSerializer(serializers.ModelSerializer):
    class Meta:
        model = TheatreHall
        fields = "__all__"


class PerformanceSerializer(serializers.ModelSerializer):
    play = serializers.CharField(source="play.title", read_only=True)
    theatre_hall = serializers.CharField(source="theatre_hall.name", read_only=True)
    class Meta:
        model = Performance
        fields = ("id", "play", "theatre_hall", "show_time")


class PerformanceListSerializer(PerformanceSerializer):
    play = PlaySerializer(many=False, read_only=True)
    theatre_hall = TheatreHallSerializer(many=False, read_only=True)
    tickets_available = serializers.IntegerField(read_only=True)

    class Meta:
        model = Performance
        fields = ("id", "play", "theatre_hall", "show_time", "tickets_available")


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ("username",)


class TicketSerializer(serializers.ModelSerializer):

    def validate(self, attrs):
        data = super(TicketSerializer, self).validate(attrs)
        Ticket.validate_seat(
            attrs["seat"],
            attrs["performance"].theatre_hall.seats_in_row,
            serializers.ValidationError
        )
        Ticket.validate_row(
            attrs["row"],
            attrs["performance"].theatre_hall.rows,
            serializers.ValidationError
        )
        return data

    performance_title = serializers.CharField(source="performance.play.title", read_only=True)
    performance = serializers.PrimaryKeyRelatedField(
        queryset=Performance.objects.all(),
        write_only=True
    )
    class Meta:
        model = Ticket
        fields = ("id", "row", "seat", "performance","performance_title")


class ReservationSerializer(serializers.ModelSerializer):
    user = UserSerializer(many=False, read_only=True)
    tickets = TicketSerializer(many=True, read_only=False, allow_empty=False)

    class Meta:
        model = Reservation
        fields = ("id", "user", "tickets", "created_at")

    def create(self, validated_data):
        with transaction.atomic():
            tickets_data = validated_data.pop("tickets")
            reservation = Reservation.objects.create(**validated_data)
            for ticket_data in tickets_data:
                Ticket.objects.create(reservation=reservation, **ticket_data)
            return reservation


class ReservationShortSerializer(serializers.ModelSerializer):
    class Meta:
        model = Reservation
        fields = ("id", "user", "created_at")


class ReservationListSerializer(ReservationSerializer):
    tickets = TicketSerializer(many=True, read_only=False, allow_empty=False)


class TicketListSerializer(serializers.ModelSerializer):
    class Meta:
        model = Ticket
        fields = ("id", "row", "seat", "reservation", "performance")
    reservation = ReservationShortSerializer(many=False, read_only=True)
    performance = PerformanceSerializer(many=False, read_only=True)