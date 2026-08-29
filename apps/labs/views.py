# # from rest_framework import viewsets
# # from rest_framework.permissions import IsAuthenticated
# # from .models import Lab
# # from .serializers import LabSerializer
# # from apps.users.permissions import IsLabAdmin

# # from rest_framework.views import APIView
# # from rest_framework.response import Response
# # from rest_framework.permissions import IsAuthenticated

# # from django.db.models import Count, Sum, Q
# # from django.utils import timezone
# # from datetime import timedelta

# # from apps.bookings.models import Booking
# # from apps.tests.models import BookingTest
# # from apps.assignments.models import Assignment

# # class LabViewSet(viewsets.ModelViewSet):
# #     serializer_class = LabSerializer
# #     # permission_classes = [IsAuthenticated]
# #     permission_classes = [IsLabAdmin]
    

# #     def get_queryset(self):
# #         user = self.request.user
# #         if user.is_superuser:
# #             return Lab.objects.all()
# #         if user.lab_id:
# #             return Lab.objects.filter(id=user.lab_id)
# #         return Lab.objects.none()

# #     def get_permissions(self):
# #         if self.action in ("create", "update", "partial_update", "destroy"):
# #             return [IsLabAdmin()]
# #         return super().get_permissions()

# # class DashboardStatsView(APIView):
# #     permission_classes = [IsAuthenticated]

# #     def get(self, request):
# #         lab = request.user.lab

# #         # 📅 Time filters
# #         today = timezone.now().date()
# #         last_7_days = today - timedelta(days=7)

# #         # 🧪 BOOKINGS
# #         total_bookings = Booking.objects.filter(lab=lab).count()

# #         bookings_today = Booking.objects.filter(
# #             lab=lab,
# #             created_at__date=today
# #         ).count()

# #         bookings_last_7_days = Booking.objects.filter(
# #             lab=lab,
# #             created_at__date__gte=last_7_days
# #         ).count()

# #         # 💰 REVENUE (based on test price)
# #         revenue = BookingTest.objects.filter(
# #             booking__lab=lab
# #         ).aggregate(total=Sum("test__price"))["total"] or 0

# #         # 🧬 MOST COMMON TESTS
# #         top_tests = (
# #             BookingTest.objects.filter(booking__lab=lab)
# #             .values("test__name")
# #             .annotate(count=Count("id"))
# #             .order_by("-count")[:5]
# #         )

# #         # 🚚 PHLEBO PERFORMANCE
# #         phlebo_stats = (
# #             Assignment.objects.filter(booking__lab=lab)
# #             .values("phlebotomist__email")
# #             .annotate(
# #                 total_tasks=Count("id"),
# #                 completed_tasks=Count("id", filter=Q(status="COMPLETED"))
# #             )
# #             .order_by("-completed_tasks")[:5]
# #         )

# #         return Response({
# #             "bookings": {
# #                 "total": total_bookings,
# #                 "today": bookings_today,
# #                 "last_7_days": bookings_last_7_days
# #             },
# #             "revenue": revenue,
# #             "top_tests": list(top_tests),
# #             "phlebotomists": list(phlebo_stats)
# #         })

# from rest_framework import viewsets, status
# from rest_framework.permissions import IsAuthenticated, AllowAny
# from rest_framework.views import APIView
# from rest_framework.response import Response

# from django.db.models import Count, Sum, Q
# from django.utils import timezone
# from datetime import timedelta

# from .models import Lab
# from .serializers import LabSerializer, LabRegistrationSerializer

# from apps.users.permissions import IsLabAdmin
# from apps.bookings.models import Booking
# from apps.tests.models import BookingTest
# from apps.assignments.models import Assignment

# class LabViewSet(viewsets.ModelViewSet):
#     serializer_class = LabSerializer
#     permission_classes = [IsLabAdmin]

# def get_queryset(self):
#     user = self.request.user

#     if user.is_superuser:
#         return Lab.objects.all()

#     if user.lab_id:
#         return Lab.objects.filter(id=user.lab_id)

#     return Lab.objects.none()

# def get_permissions(self):
#     if self.action in (
#         "create",
#         "update",
#         "partial_update",
#         "destroy",
#     ):
#         return [IsLabAdmin()]

#     return super().get_permissions()

# class LabRegistrationView(APIView):
# # """
# # Public endpoint for registering a new laboratory.

# # Creates:
# # 1. Lab
# # 2. First LAB_ADMIN user linked to that Lab

#     permission_classes = [AllowAny]

#     def post(self, request):
#         serializer = LabRegistrationSerializer(data=request.data)
#         serializer.is_valid(raise_exception=True)

#         result = serializer.save()

#         lab = result["lab"]
#         user = result["user"]

#         return Response(
#             {
#                 "message": "Laboratory registered successfully.",
#                 "lab": {
#                     "id": str(lab.id),
#                     "name": lab.name,
#                     "code": lab.code,
#                 },
#                 "user": {
#                     "id": str(user.id),
#                     "email": user.email,
#                     "first_name": user.first_name,
#                     "last_name": user.last_name,
#                     "role": user.role,
#                 },
#             },
#             status=status.HTTP_201_CREATED,
#         )

# class DashboardStatsView(APIView):
#     permission_classes = [IsAuthenticated]

#     def get(self, request):
#         lab = request.user.lab

#         if not lab:
#             return Response(
#                 {"detail": "User is not associated with a laboratory."},
#                 status=status.HTTP_400_BAD_REQUEST,
#             )

#         # Time filters
#         today = timezone.now().date()
#         last_7_days = today - timedelta(days=7)

#         # BOOKINGS
#         total_bookings = Booking.objects.filter(lab=lab).count()

#         bookings_today = Booking.objects.filter(
#             lab=lab,
#             created_at__date=today,
#         ).count()

#         bookings_last_7_days = Booking.objects.filter(
#             lab=lab,
#             created_at__date__gte=last_7_days,
#         ).count()

#         # REVENUE
#         revenue = (
#             BookingTest.objects.filter(booking__lab=lab)
#             .aggregate(total=Sum("test__price"))["total"]
#             or 0
#         )

#         # MOST COMMON TESTS
#         top_tests = (
#             BookingTest.objects.filter(booking__lab=lab)
#             .values("test__name")
#             .annotate(count=Count("id"))
#             .order_by("-count")[:5]
#         )

#         # PHLEBOTOMIST PERFORMANCE
#         phlebo_stats = (
#             Assignment.objects.filter(booking__lab=lab)
#             .values("phlebotomist__email")
#             .annotate(
#                 total_tasks=Count("id"),
#                 completed_tasks=Count(
#                     "id",
#                     filter=Q(status="COMPLETED"),
#                 ),
#             )
#             .order_by("-completed_tasks")[:5]
#         )

#         return Response(
#             {
#                 "bookings": {
#                     "total": total_bookings,
#                     "today": bookings_today,
#                     "last_7_days": bookings_last_7_days,
#                 },
#                 "revenue": revenue,
#                 "top_tests": list(top_tests),
#                 "phlebotomists": list(phlebo_stats),
#             }
#         )


from rest_framework import viewsets, status
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.views import APIView
from rest_framework.response import Response

from django.db.models import Count, Sum, Q
from django.utils import timezone
from datetime import timedelta

from .models import Lab
from .serializers import LabSerializer, LabRegistrationSerializer

from apps.users.permissions import IsLabAdmin
from apps.bookings.models import Booking
from apps.tests.models import BookingTest
from apps.assignments.models import Assignment


class LabViewSet(viewsets.ModelViewSet):
    queryset = Lab.objects.all()
    serializer_class = LabSerializer
    permission_classes = [IsLabAdmin]

    def get_queryset(self):
        user = self.request.user

        if user.is_superuser:
            return Lab.objects.all()

        if user.lab_id:
            return Lab.objects.filter(id=user.lab_id)

        return Lab.objects.none()

    def get_permissions(self):
        if self.action in (
            "create",
            "update",
            "partial_update",
            "destroy",
        ):
            return [IsLabAdmin()]

        return super().get_permissions()


class LabRegistrationView(APIView):

    permission_classes = [AllowAny]

    def post(self, request):
        serializer = LabRegistrationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        result = serializer.save()

        lab = result["lab"]
        user = result["user"]

        return Response(
            {
                "message": "Laboratory registered successfully.",
                "lab": {
                    "id": str(lab.id),
                    "name": lab.name,
                    "code": lab.code,
                },
                "user": {
                    "id": str(user.id),
                    "email": user.email,
                    "first_name": user.first_name,
                    "last_name": user.last_name,
                    "role": user.role,
                },
            },
            status=status.HTTP_201_CREATED,
        )


class DashboardStatsView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        lab = request.user.lab

        if not lab:
            return Response(
                {
                    "detail": "User is not associated with a laboratory."
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        today = timezone.now().date()
        last_7_days = today - timedelta(days=7)

        # BOOKINGS
        total_bookings = Booking.objects.filter(
            lab=lab
        ).count()

        bookings_today = Booking.objects.filter(
            lab=lab,
            created_at__date=today,
        ).count()

        bookings_last_7_days = Booking.objects.filter(
            lab=lab,
            created_at__date__gte=last_7_days,
        ).count()

        # REVENUE
        revenue = (
            BookingTest.objects.filter(
                booking__lab=lab
            )
            .aggregate(
                total=Sum("test__price")
            )["total"]
            or 0
        )

        # MOST COMMON TESTS
        top_tests = (
            BookingTest.objects.filter(
                booking__lab=lab
            )
            .values("test__name")
            .annotate(
                count=Count("id")
            )
            .order_by("-count")[:5]
        )

        # PHLEBOTOMIST PERFORMANCE
        phlebo_stats = (
            Assignment.objects.filter(
                booking__lab=lab
            )
            .values("phlebotomist__email")
            .annotate(
                total_tasks=Count("id"),
                completed_tasks=Count(
                    "id",
                    filter=Q(status="COMPLETED"),
                ),
            )
            .order_by("-completed_tasks")[:5]
        )

        return Response(
            {
                "bookings": {
                    "total": total_bookings,
                    "today": bookings_today,
                    "last_7_days": bookings_last_7_days,
                },
                "revenue": revenue,
                "top_tests": list(top_tests),
                "phlebotomists": list(phlebo_stats),
            }
        )