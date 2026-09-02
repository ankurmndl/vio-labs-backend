from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status

from apps.labs.models import Lab
from apps.users.models import User
from apps.patients.models import Patient
from apps.bookings.models import Booking
from apps.tests.models import Test


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def dashboard(request):

    if not request.user.is_superuser:
        return Response(
            {
                "detail": "You do not have permission to access the platform dashboard."
            },
            status=status.HTTP_403_FORBIDDEN,
        )

    return Response(
        {
            # SaaS customers
            "total_labs": Lab.objects.count(),
            "active_labs": Lab.objects.filter(is_active=True).count(),

            # People using the platform
            "total_users": User.objects.count(),
            "active_users": User.objects.filter(is_active=True).count(),

            # Platform data
            "total_patients": Patient.objects.count(),
            "total_bookings": Booking.objects.count(),
            "total_tests": Test.objects.count(),
        }
    )