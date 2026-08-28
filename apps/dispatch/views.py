# from django.shortcuts import render

# # Create your views here.
# from rest_framework.views import APIView
# from rest_framework.response import Response
# from rest_framework.permissions import IsAuthenticated

# from apps.bookings.models import Booking
# from apps.users.models import User

# from .services.optimizer import optimize_routes
# from .services.dispatcher import apply_dispatch_result


# class OptimizeDispatchView(APIView):
#     permission_classes = [IsAuthenticated]

#     def post(self, request):
#         lab = request.user.lab

#         bookings = Booking.objects.filter(
#             lab=lab,
#             status="BOOKED"
#         )

#         if not bookings.exists():
#             return Response({"message": "No bookings available"})

#         phlebos = User.objects.filter(
#             lab=lab,
#             role="PHLEBOTOMIST",
#             is_active=True
#         )

#         if not phlebos.exists():
#             return Response({"message": "No phlebotomists available"})

#         # 🔥 Run VRP
#         result = optimize_routes(lab.id)

#         if "error" in result:
#             return Response(result, status=400)

#         # 🔥 Apply result
#         created = apply_dispatch_result(lab, result)

#         return Response({
#             "message": "Dispatch completed",
#             "assignments_created": created
#         })

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated

from apps.bookings.models import Booking
from apps.users.models import User

from .services.optimizer import optimize_routes
from .services.dispatcher import apply_dispatch_result


class OptimizeDispatchView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        lab = request.user.lab

        # ---------------------------------------------------------
        # Dispatch date
        # ---------------------------------------------------------
        dispatch_date = request.data.get("dispatch_date")

        if not dispatch_date:
            return Response(
                {
                    "error": "dispatch_date is required"
                },
                status=400,
            )

        # ---------------------------------------------------------
        # Bookings
        # ---------------------------------------------------------
        bookings = Booking.objects.filter(
            lab=lab,
            status="BOOKED",
            scheduled_at__date=dispatch_date,
        )

        if not bookings.exists():
            return Response(
                {
                    "error": "No bookings available",
                    "dispatch_date": dispatch_date,
                },
                status=400,
            )

        # ---------------------------------------------------------
        # Available phlebotomists
        # ---------------------------------------------------------
        phlebos = User.objects.filter(
            lab=lab,
            role="PHLEBOTOMIST",
            is_active=True,
        )

        if not phlebos.exists():
            return Response(
                {
                    "error": "No phlebotomists available",
                    "dispatch_date": dispatch_date,
                },
                status=400,
            )

        # ---------------------------------------------------------
        # Run VRP optimization
        # ---------------------------------------------------------
        result = optimize_routes(
            lab.id,
            dispatch_date,
        )

        if "error" in result:
            return Response(
                result,
                status=400,
            )

        # ---------------------------------------------------------
        # Apply optimized result
        # ---------------------------------------------------------
        created = apply_dispatch_result(
            lab,
            result,
        )

        return Response(
            {
                "message": "Dispatch completed",
                "dispatch_date": dispatch_date,
                "assignments_created": created,
            },
            status=200,
        )