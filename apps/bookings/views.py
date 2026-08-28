# from rest_framework import viewsets
# from rest_framework.decorators import action
# from rest_framework.response import Response
# from rest_framework.permissions import IsAuthenticated
# from .models import Booking
# from .serializers import BookingSerializer
# from django_filters.rest_framework import DjangoFilterBackend
# from rest_framework.filters import SearchFilter, OrderingFilter

# # class BookingViewSet(viewsets.ModelViewSet):
# #     serializer_class = BookingSerializer
# #     permission_classes = [IsAuthenticated]
# #     filterset_fields = ["status", "priority", "patient"]
# #     search_fields = ["patient__first_name", "patient__last_name", "notes"]
# #     ordering_fields = ["created_at", "scheduled_at", "priority", "status"]

# #     def get_queryset(self):
# #         user = self.request.user
# #         if user.is_superuser:
# #             return Booking.objects.select_related("patient", "lab", "created_by").all()
# #         return Booking.objects.select_related("patient", "lab", "created_by").filter(lab=user.lab)

# #     def perform_create(self, serializer):
# #         serializer.save(created_by=self.request.user, lab=self.request.user.lab)

# #     @action(detail=True, methods=["patch"])
# #     def transition(self, request, pk=None):
# #         booking = self.get_object()
# #         new_status = request.data.get("status")
# #         if new_status not in Booking.Status.values:
# #             return Response({"error": f"Invalid status: {new_status}"}, status=400)
# #         booking.status = new_status
# #         booking.save(update_fields=["status", "updated_at"])
# #         return Response(BookingSerializer(booking).data)

# class BookingViewSet(viewsets.ModelViewSet):
#     serializer_class = BookingSerializer
#     permission_classes = [IsAuthenticated]

#     filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
#     filterset_fields = ["status", "priority", "patient"]
#     search_fields = ["patient__first_name", "patient__last_name", "notes"]
#     ordering_fields = ["created_at", "scheduled_at", "priority", "status"]

#     def get_queryset(self):
#         user = self.request.user
#         if user.is_superuser:
#             return Booking.objects.select_related("patient", "lab", "created_by").all()
#         return Booking.objects.select_related("patient", "lab", "created_by").filter(lab=user.lab)

#     # def perform_create(self, serializer):
#     #     serializer.save(created_by=self.request.user, lab=self.request.user.lab)

#     def perform_create(self, serializer):
#         lat = self.request.data.get("latitude")
#         lng = self.request.data.get("longitude")

#         serializer.save(
#             created_by=self.request.user,
#             lab=self.request.user.lab,
#             location_source="GPS" if lat and lng else "MANUAL"
#         )

#     @action(detail=True, methods=["patch"])
#     def transition(self, request, pk=None):
#         booking = self.get_object()
#         new_status = request.data.get("status")

#         if new_status not in Booking.Status.values:
#             return Response({"error": f"Invalid status: {new_status}"}, status=400)

#         ALLOWED_TRANSITIONS = {
#             "BOOKED": ["ASSIGNED", "CANCELLED"],
#             "ASSIGNED": ["EN_ROUTE", "CANCELLED"],
#             "EN_ROUTE": ["COLLECTED"],
#             "COLLECTED": ["PROCESSING"],
#             "PROCESSING": ["REPORT_READY"],
#             "REPORT_READY": ["COMPLETED"],
#         }

#         allowed = ALLOWED_TRANSITIONS.get(booking.status, [])

#         if new_status not in allowed:
#             return Response(
#                 {"error": f"Cannot transition from {booking.status} to {new_status}"},
#                 status=400
#             )

#         booking.status = new_status
#         booking.save(update_fields=["status", "updated_at"])

#         return Response(BookingSerializer(booking).data)

from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter

from .models import Booking
from .serializers import BookingSerializer
from apps.users.permissions import IsLabAdmin


class BookingViewSet(viewsets.ModelViewSet):
    serializer_class = BookingSerializer
    permission_classes = [IsAuthenticated]

    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ["status", "priority", "patient"]
    search_fields = ["patient__first_name", "patient__last_name", "notes"]
    ordering_fields = ["created_at", "scheduled_at", "priority", "status"]

    def get_queryset(self):
        user = self.request.user

        queryset = Booking.objects.select_related(
            "patient",
            "lab",
            "created_by",
        )

        if user.is_superuser:
            return queryset

        return queryset.filter(lab=user.lab)

    def get_permissions(self):
        if self.action == "transition":
            return [IsLabAdmin()]
        return [IsAuthenticated()]

    @action(detail=True, methods=["patch"])
    def transition(self, request, pk=None):
        booking = self.get_object()
        new_status = request.data.get("status")

        if new_status not in Booking.Status.values:
            return Response(
                {"error": f"Invalid status: {new_status}"},
                status=400,
            )

        ALLOWED_TRANSITIONS = {
            Booking.Status.BOOKED: [Booking.Status.ASSIGNED, Booking.Status.CANCELLED],
            Booking.Status.ASSIGNED: [Booking.Status.EN_ROUTE, Booking.Status.CANCELLED],
            Booking.Status.EN_ROUTE: [Booking.Status.COLLECTED],
            Booking.Status.COLLECTED: [Booking.Status.PROCESSING],
            Booking.Status.PROCESSING: [Booking.Status.REPORT_READY],
            Booking.Status.REPORT_READY: [Booking.Status.COMPLETED],
        }

        allowed = ALLOWED_TRANSITIONS.get(booking.status, [])

        if new_status not in allowed:
            return Response(
                {
                    "error": (
                        f"Cannot transition from "
                        f"{booking.status} to {new_status}"
                    )
                },
                status=400,
            )

        booking.status = new_status
        booking.save(update_fields=["status", "updated_at"])

        return Response(BookingSerializer(booking).data)