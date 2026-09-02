# from rest_framework.decorators import api_view, permission_classes
# from rest_framework.permissions import IsAuthenticated
# from rest_framework.response import Response
# from rest_framework import status

# from apps.labs.models import Lab
# from apps.users.models import User
# from apps.patients.models import Patient
# from apps.bookings.models import Booking
# from apps.tests.models import Test


# @api_view(["GET"])
# @permission_classes([IsAuthenticated])
# def dashboard(request):

#     if not request.user.is_superuser:
#         return Response(
#             {
#                 "detail": "You do not have permission to access the platform dashboard."
#             },
#             status=status.HTTP_403_FORBIDDEN,
#         )

#     return Response(
#         {
#             # SaaS customers
#             "total_labs": Lab.objects.count(),
#             "active_labs": Lab.objects.filter(is_active=True).count(),

#             # People using the platform
#             "total_users": User.objects.count(),
#             "active_users": User.objects.filter(is_active=True).count(),

#             # Platform data
#             "total_patients": Patient.objects.count(),
#             "total_bookings": Booking.objects.count(),
#             "total_tests": Test.objects.count(),
#         }
#     )

from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status

from django.shortcuts import get_object_or_404

from apps.labs.models import Lab
from apps.users.models import User
from apps.patients.models import Patient
from apps.bookings.models import Booking
from apps.tests.models import Test


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def dashboard(request):

    # Only Platform Superuser can access
    if not request.user.is_superuser:
        return Response(
            {
                "detail": (
                    "You do not have permission to access "
                    "the platform dashboard."
                )
            },
            status=status.HTTP_403_FORBIDDEN,
        )

    return Response(
        {
            # SaaS customers
            "total_labs": Lab.objects.count(),
            "active_labs": Lab.objects.filter(
                is_active=True
            ).count(),

            # People using the platform
            "total_users": User.objects.count(),
            "active_users": User.objects.filter(
                is_active=True
            ).count(),

            # Platform data
            "total_patients": Patient.objects.count(),
            "total_bookings": Booking.objects.count(),
            "total_tests": Test.objects.count(),
        }
    )


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def lab_dashboard(request, lab_id):

    # Only Platform Superuser can access
    if not request.user.is_superuser:
        return Response(
            {
                "detail": (
                    "You do not have permission to access "
                    "this laboratory."
                )
            },
            status=status.HTTP_403_FORBIDDEN,
        )

    # Get the requested lab
    lab = get_object_or_404(
        Lab,
        id=lab_id,
    )

    # USERS
    total_users = User.objects.filter(
        lab=lab
    ).count()

    active_users = User.objects.filter(
        lab=lab,
        is_active=True,
    ).count()

    # BOOKINGS
    total_bookings = Booking.objects.filter(
        lab=lab
    ).count()

    # TESTS
    total_tests = Test.objects.filter(
        lab=lab
    ).count()

    # LAST ACTIVITY
    # Currently based on latest booking or latest user update.
    last_booking = (
        Booking.objects.filter(
            lab=lab
        )
        .order_by("-created_at")
        .values_list(
            "created_at",
            flat=True,
        )
        .first()
    )

    last_user_update = (
        User.objects.filter(
            lab=lab
        )
        .order_by("-updated_at")
        .values_list(
            "updated_at",
            flat=True,
        )
        .first()
    )

    activity_dates = [
        activity_date
        for activity_date in [
            last_booking,
            last_user_update,
        ]
        if activity_date is not None
    ]

    last_activity = (
        max(activity_dates)
        if activity_dates
        else None
    )

    return Response(
        {
            "lab_id": str(lab.id),

            "users": {
                "total": total_users,
                "active": active_users,
            },

            "bookings": {
                "total": total_bookings,
            },

            "tests": {
                "total": total_tests,
            },

            "last_activity": last_activity,
        }
    )