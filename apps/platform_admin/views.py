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

@api_view(["GET"])
@permission_classes([IsAuthenticated])
def platform_users(request):

    # Platform access only
    if not request.user.is_superuser:
        return Response(
            {
                "detail": (
                    "You do not have permission to access "
                    "platform users."
                )
            },
            status=status.HTTP_403_FORBIDDEN,
        )

    users = (
        User.objects
        .select_related("lab")
        .order_by("-created_at")
    )

    user_data = []

    for user in users:
        user_data.append(
            {
                "id": str(user.id),
                "email": user.email,
                "first_name": user.first_name,
                "last_name": user.last_name,
                "phone": user.phone,
                "role": user.role,
                "is_active": user.is_active,
                "is_superuser": user.is_superuser,

                "lab": (
                    {
                        "id": str(user.lab.id),
                        "name": user.lab.name,
                        "code": user.lab.code,
                    }
                    if user.lab
                    else None
                ),

                "created_at": user.created_at,
                "updated_at": user.updated_at,
            }
        )

    return Response(user_data)

@api_view(["GET"])
@permission_classes([IsAuthenticated])
def platform_user_detail(request, user_id):

    if not request.user.is_superuser:
        return Response(
            {
                "detail": (
                    "You do not have permission to access "
                    "platform user details."
                )
            },
            status=status.HTTP_403_FORBIDDEN,
        )

    try:
        user = (
            User.objects
            .select_related("lab")
            .get(id=user_id)
        )

    except User.DoesNotExist:
        return Response(
            {
                "detail": "User not found."
            },
            status=status.HTTP_404_NOT_FOUND,
        )

    return Response(
        {
            "id": str(user.id),
            "email": user.email,
            "first_name": user.first_name,
            "last_name": user.last_name,
            "phone": user.phone,
            "role": user.role,
            "is_active": user.is_active,
            "is_superuser": user.is_superuser,
            "created_at": user.created_at,
            "updated_at": user.updated_at,

            "lab": (
                {
                    "id": str(user.lab.id),
                    "name": user.lab.name,
                    "code": user.lab.code,
                }
                if user.lab
                else None
            ),

            "phlebotomist_profile": (
                {
                    "home_address": user.phlebotomist_profile.home_address,
                    "home_latitude": user.phlebotomist_profile.home_latitude,
                    "home_longitude": user.phlebotomist_profile.home_longitude,
                }
                if hasattr(user, "phlebotomist_profile")
                else None
            ),
        }
    )

@api_view(["GET"])
@permission_classes([IsAuthenticated])
def platform_bookings(request):

    if not request.user.is_superuser:
        return Response(
            {
                "detail": (
                    "You do not have permission to access "
                    "platform bookings."
                )
            },
            status=status.HTTP_403_FORBIDDEN,
        )

    bookings = (
        Booking.objects
        .select_related(
            "lab",
            "patient",
        )
        .order_by("-created_at")
    )

    data = []

    for booking in bookings:
        data.append(
            {
                "id": str(booking.id),

                "lab": (
                    {
                        "id": str(booking.lab.id),
                        "name": booking.lab.name,
                        "code": booking.lab.code,
                    }
                    if booking.lab
                    else None
                ),

                "patient": (
                    {
                        "id": str(booking.patient.id),
                        "name": (
                            f"{booking.patient.first_name} "
                            f"{booking.patient.last_name}"
                        ).strip(),
                        "phone": getattr(
                            booking.patient,
                            "phone",
                            "",
                        ),
                    }
                    if booking.patient
                    else None
                ),

                "status": booking.status,

                "created_at": booking.created_at,

                # Add test count without exposing unnecessary
                # booking internals to the platform UI.
                "tests_count": booking.booking_tests.count(),
            }
        )

    return Response(data)