

# from rest_framework import viewsets
# from rest_framework.permissions import IsAuthenticated
# from rest_framework.decorators import action
# from rest_framework.response import Response
# from django_filters.rest_framework import DjangoFilterBackend
# from rest_framework.filters import OrderingFilter
# from django.utils import timezone

# from .models import Assignment
# from .serializers import AssignmentSerializer


# class AssignmentViewSet(viewsets.ModelViewSet):
#     serializer_class = AssignmentSerializer
#     permission_classes = [IsAuthenticated]

#     filter_backends = [DjangoFilterBackend, OrderingFilter]
#     filterset_fields = ["status", "phlebotomist"]
#     ordering_fields = ["assigned_at", "status"]

#     def get_queryset(self):
#         user = self.request.user

#         if user.is_superuser:
#             return Assignment.objects.select_related("booking", "phlebotomist").all()

#         if user.role == "PHLEBOTOMIST":
#             return Assignment.objects.select_related("booking", "phlebotomist").filter(
#                 phlebotomist=user
#             )

#         return Assignment.objects.select_related("booking", "phlebotomist").filter(
#             lab=user.lab
#         )

#     def perform_create(self, serializer):
#         assignment = serializer.save(lab=self.request.user.lab)

#         # 🔥 Sync booking status
#         booking = assignment.booking
#         booking.status = "ASSIGNED"
#         booking.save(update_fields=["status", "updated_at"])

#     # 🔥 ACCEPT TASK
#     @action(detail=True, methods=["post"])
#     def accept(self, request, pk=None):
#         assignment = self.get_object()

#         if assignment.phlebotomist != request.user:
#             return Response({"error": "Not your task"}, status=403)

#         if assignment.status != "PENDING":
#             return Response({"error": "Already accepted"}, status=400)

#         assignment.status = "ACCEPTED"
#         assignment.save(update_fields=["status"])

#         return Response({"status": "accepted"})

#     # 🚗 START (EN_ROUTE)
#     @action(detail=True, methods=["post"])
#     def start(self, request, pk=None):
#         assignment = self.get_object()

#         if assignment.phlebotomist != request.user:
#             return Response({"error": "Not your task"}, status=403)

#         if assignment.status != "ACCEPTED":
#             return Response({"error": "Must accept first"}, status=400)

#         assignment.status = "EN_ROUTE"
#         assignment.save(update_fields=["status"])

#         assignment.booking.status = "EN_ROUTE"
#         assignment.booking.save(update_fields=["status"])

#         return Response({"status": "en_route"})

#     # 🧪 COMPLETE
#     @action(detail=True, methods=["post"])
#     def complete(self, request, pk=None):
#         assignment = self.get_object()

#         if assignment.phlebotomist != request.user:
#             return Response({"error": "Not your task"}, status=403)

#         if assignment.status != "EN_ROUTE":
#             return Response({"error": "Must be en route"}, status=400)

#         assignment.status = "COMPLETED"
#         assignment.completed_at = timezone.now()
#         assignment.save(update_fields=["status", "completed_at"])

#         assignment.booking.status = "COLLECTED"
#         assignment.booking.save(update_fields=["status"])

#         return Response({"status": "completed"})

from django.db import transaction
from django.utils import timezone

from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated
from rest_framework.decorators import action
from rest_framework.response import Response

from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import OrderingFilter

from .models import Assignment
from .serializers import AssignmentSerializer
from apps.bookings.models import Booking


class AssignmentViewSet(viewsets.ModelViewSet):
    serializer_class = AssignmentSerializer
    permission_classes = [IsAuthenticated]

    filter_backends = [DjangoFilterBackend, OrderingFilter]
    filterset_fields = ["status", "phlebotomist", "booking__scheduled_at"]
    ordering_fields = ["assigned_at", "status"]

    # def get_queryset(self):
    #     user = self.request.user

    #     queryset = Assignment.objects.select_related(
    #         "booking",
    #         "phlebotomist",
    #     )

    #     if user.is_superuser:
    #         return queryset

    #     if user.role == "PHLEBOTOMIST":
    #         return queryset.filter(phlebotomist=user)

    #     return queryset.filter(lab=user.lab)
    def get_queryset(self):
        user = self.request.user

        queryset = Assignment.objects.select_related(
            "booking",
            "phlebotomist",
        )

        if user.is_superuser:
            pass
        elif user.role == "PHLEBOTOMIST":
            queryset = queryset.filter(
                phlebotomist=user
            )
        else:
            queryset = queryset.filter(
                lab=user.lab
            )

        dispatch_date = self.request.query_params.get(
            "dispatch_date"
        )

        if dispatch_date:
            queryset = queryset.filter(
                booking__scheduled_at__date=dispatch_date
            )

        return queryset

    @transaction.atomic
    def perform_create(self, serializer):
        assignment = serializer.save(
            lab=self.request.user.lab
        )

        booking = assignment.booking
        booking.status = Booking.Status.ASSIGNED
        booking.save(update_fields=["status", "updated_at"])

    @action(detail=True, methods=["post"])
    @transaction.atomic
    def accept(self, request, pk=None):
        assignment = self.get_object()

        if assignment.phlebotomist != request.user:
            return Response(
                {"error": "Not your task"},
                status=403,
            )

        if assignment.status != Assignment.Status.PENDING:
            return Response(
                {"error": "Assignment is not pending."},
                status=400,
            )

        assignment.status = Assignment.Status.ACCEPTED
        assignment.save(update_fields=["status"])

        return Response(
            {"status": Assignment.Status.ACCEPTED}
        )

    @action(detail=True, methods=["post"])
    @transaction.atomic
    def start(self, request, pk=None):
        assignment = self.get_object()

        if assignment.phlebotomist != request.user:
            return Response(
                {"error": "Not your task"},
                status=403,
            )

        # if assignment.status != Assignment.Status.ACCEPTED:
        #     return Response(
        #         {"error": "Assignment must be accepted first."},
        #         status=400,
        #     )
        if assignment.status != Assignment.Status.PENDING:
            return Response(
                {"error": "Assignment must be pending."},
                status=400,
            )

        assignment.status = Assignment.Status.EN_ROUTE
        assignment.save(update_fields=["status"])

        booking = assignment.booking
        booking.status = Booking.Status.EN_ROUTE
        booking.save(update_fields=["status", "updated_at"])

        return Response(
            {"status": Assignment.Status.EN_ROUTE}
        )

    @action(detail=True, methods=["post"])
    @transaction.atomic
    def complete(self, request, pk=None):
        assignment = self.get_object()

        if assignment.phlebotomist != request.user:
            return Response(
                {"error": "Not your task"},
                status=403,
            )

        if assignment.status != Assignment.Status.EN_ROUTE:
            return Response(
                {"error": "Assignment must be en route first."},
                status=400,
            )

        assignment.status = Assignment.Status.COMPLETED
        assignment.completed_at = timezone.now()
        assignment.save(
            update_fields=[
                "status",
                "completed_at",
            ]
        )

        booking = assignment.booking
        booking.status = Booking.Status.COLLECTED
        booking.save(update_fields=["status", "updated_at"])

        return Response(
            {"status": Assignment.Status.COMPLETED}
        )
    @action(detail=True, methods=["post"])
    @transaction.atomic
    def decline(self, request, pk=None):
        assignment = self.get_object()

        if assignment.phlebotomist != request.user:
            return Response(
                {"error": "Not your assignment."},
                status=403,
            )

        if assignment.status not in [
            Assignment.Status.PENDING,
            Assignment.Status.EN_ROUTE,
        ]:
            return Response(
                {
                    "error": (
                        "This assignment cannot be "
                        "reported as an issue."
                    )
                },
                status=400,
            )

        assignment.status = Assignment.Status.DECLINED
        assignment.notes = request.data.get(
            "notes",
            "",
        )

        assignment.save(
            update_fields=[
                "status",
                "notes",
            ]
        )

        return Response(
            {
                "status": Assignment.Status.DECLINED,
                "message": "Issue reported successfully.",
            }
        )
    