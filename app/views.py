from django.db.models import F
from django.db.models.aggregates import Count
from rest_framework import viewsets
from rest_framework.pagination import PageNumberPagination
from rest_framework.permissions import BasePermission, SAFE_METHODS

from app.models import Genre, Actor, Play, TheatreHall, Performance, Reservation, Ticket
from app.serializers import GenreSerializer, ActorSerializer, PlaySerializer, PlayListSerializer, TheatreHallSerializer, \
    PerformanceSerializer, PerformanceListSerializer, ReservationSerializer, TicketSerializer, TicketListSerializer, \
    ReservationListSerializer


class IsAdminOrReadOnly(BasePermission):
    def has_permission(self, request, view):
        return (
            request.method in SAFE_METHODS
            or request.user.is_staff
        )

class GenreViewSet(viewsets.ModelViewSet):
    queryset = Genre.objects.all()
    serializer_class = GenreSerializer


class ActorViewSet(viewsets.ModelViewSet):
    queryset = Actor.objects.all()
    serializer_class = ActorSerializer


class PlayViewSet(viewsets.ModelViewSet):
    queryset = Play.objects.all()
    serializer_class = PlaySerializer
    permission_classes = [IsAdminOrReadOnly]

    def get_queryset(self):
        queryset = self.queryset

        actor = self.request.query_params.get("actors")
        genre = self.request.query_params.get("genres")

        if actor:
            queryset = queryset.filter(actors__id=actor)
        if genre:
            queryset = queryset.filter(genres__id=genre)

        if self.action == "list":
            return queryset.prefetch_related("genres", "actors")
        return queryset.distinct()

    def get_serializer_class(self):
        if self.action == "list":
            return PlayListSerializer
        return PlaySerializer


class TheatreHallViewSet(viewsets.ModelViewSet):
    queryset = TheatreHall.objects.all()
    serializer_class = TheatreHallSerializer


class PerformanceViewSet(viewsets.ModelViewSet):
    queryset = Performance.objects.all()
    serializer_class = PerformanceSerializer

    def get_serializer_class(self):
        if self.action == "list":
            return PerformanceListSerializer
        return PerformanceSerializer

    def get_queryset(self):
        queryset = self.queryset

        play = self.request.query_params.get("play")
        theatre_hall = self.request.query_params.get("theatre_hall")

        if play:
            queryset = queryset.filter(play__id=play)
        if theatre_hall:
            queryset = queryset.filter(theatre_hall__id=theatre_hall)

        if self.action == "list":
            queryset = (
                queryset.select_related("theatre_hall", "play")
                .annotate(
                    tickets_available=(
                        F("theatre_hall__rows") * F("theatre_hall__seats_in_row")
                        - Count("tickets")
                    )
                )
            )
            return queryset
        return queryset.distinct()


class ReservationPagination(PageNumberPagination):
    page_size = 3
    page_query_param = "page_size"
    max_page_size = 5


class ReservationViewSet(viewsets.ModelViewSet):
    queryset = Reservation.objects.all()
    serializer_class = ReservationSerializer
    pagination_class = ReservationPagination

    def get_serializer_class(self):
        if self.action == "list":
            return ReservationListSerializer
        return ReservationSerializer

    def get_queryset(self):
        queryset = self.queryset.filter(user=self.request.user)

        if self.action == "list":
            return queryset.prefetch_related("tickets")
        return queryset

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class TicketViewSet(viewsets.ModelViewSet):
    queryset = Ticket.objects.all()
    serializer_class = TicketSerializer

    def get_serializer_class(self):
        if self.action == "list":
            return TicketListSerializer
        return TicketSerializer

    def get_queryset(self):
        queryset = self.queryset

        if self.action == "list":
            return queryset.select_related("reservation", "performance")
        return queryset
