# # # from rest_framework import serializers
# # # from .models import Assignment


# # # class AssignmentSerializer(serializers.ModelSerializer):
# # #     class Meta:
# # #         model = Assignment
# # #         fields = "__all__"
# # #         read_only_fields = ["id", "lab", "assigned_at", "completed_at"]

# # #     def validate(self, data):
# # #         request = self.context["request"]
# # #         booking = data.get("booking")
# # #         phlebo = data.get("phlebotomist")

# # #         # 🔒 Booking must belong to user's lab
# # #         if booking.lab != request.user.lab:
# # #             raise serializers.ValidationError("Booking must belong to your lab")

# # #         # 🔒 Phlebotomist must belong to same lab
# # #         if phlebo and phlebo.lab != request.user.lab:
# # #             raise serializers.ValidationError("Phlebotomist must belong to your lab")

# # #         # 🔒 Ensure correct role
# # #         if phlebo and phlebo.role != "PHLEBOTOMIST":
# # #             raise serializers.ValidationError("User is not a phlebotomist")

# # #         return data

# # from rest_framework import serializers
# # from .models import Assignment
# # from apps.bookings.models import Booking
# # from apps.users.models import User


# # # 🔥 Minimal Booking Serializer (for map)
# # class BookingMiniSerializer(serializers.ModelSerializer):
# #     class Meta:
# #         model = Booking
# #         fields = ["id", "latitude", "longitude", "collection_address"]


# # # 🔥 Minimal User Serializer
# # class UserMiniSerializer(serializers.ModelSerializer):
# #     class Meta:
# #         model = User
# #         fields = ["id", "email"]


# # class AssignmentSerializer(serializers.ModelSerializer):
# #     # 🔥 ADD THESE
# #     booking = BookingMiniSerializer(read_only=True)
# #     phlebo = UserMiniSerializer(source="phlebotomist", read_only=True)

# #     class Meta:
# #         model = Assignment
# #         fields = "__all__"
# #         read_only_fields = ["id", "lab", "assigned_at", "completed_at"]

# #     def validate(self, data):
# #         request = self.context["request"]
# #         booking = data.get("booking")
# #         phlebo = data.get("phlebotomist")

# #         if booking.lab != request.user.lab:
# #             raise serializers.ValidationError("Booking must belong to your lab")

# #         if phlebo and phlebo.lab != request.user.lab:
# #             raise serializers.ValidationError("Phlebotomist must belong to your lab")

# #         if phlebo and phlebo.role != "PHLEBOTOMIST":
# #             raise serializers.ValidationError("User is not a phlebotomist")

# #         return data

# from rest_framework import serializers

# from .models import Assignment
# from apps.bookings.models import Booking
# from apps.users.models import User


# class BookingMiniSerializer(serializers.ModelSerializer):
#     class Meta:
#         model = Booking
#         fields = [
#             "id",
#             "latitude",
#             "longitude",
#             "collection_address",
#         ]


# class UserMiniSerializer(serializers.ModelSerializer):
#     class Meta:
#         model = User
#         fields = [
#             "id",
#             "email",
#         ]


# class AssignmentSerializer(serializers.ModelSerializer):
#     # ---------- Write fields ----------
#     booking = serializers.PrimaryKeyRelatedField(
#         queryset=Booking.objects.all()
#     )

#     phlebotomist = serializers.PrimaryKeyRelatedField(
#         queryset=User.objects.filter(role="PHLEBOTOMIST")
#     )

#     # ---------- Read fields ----------
#     booking_details = BookingMiniSerializer(
#         source="booking",
#         read_only=True,
#     )

#     phlebotomist_details = UserMiniSerializer(
#         source="phlebotomist",
#         read_only=True,
#     )

#     class Meta:
#         model = Assignment

#         fields = [
#             "id",
#             "booking",
#             "booking_details",
#             "phlebotomist",
#             "phlebotomist_details",
#             "status",
#             "notes",
#             "lab",
#             "assigned_at",
#             "completed_at",
#         ]

#         read_only_fields = [
#             "id",
#             "lab",
#             "assigned_at",
#             "completed_at",
#         ]

#     def validate(self, data):
#         request = self.context["request"]

#         booking = data["booking"]
#         phlebotomist = data["phlebotomist"]

#         # Booking must belong to same lab
#         if booking.lab_id != request.user.lab_id:
#             raise serializers.ValidationError(
#                 {
#                     "booking": "Booking must belong to your lab."
#                 }
#             )

#         # Phlebotomist must belong to same lab
#         if phlebotomist.lab_id != request.user.lab_id:
#             raise serializers.ValidationError(
#                 {
#                     "phlebotomist": "Phlebotomist must belong to your lab."
#                 }
#             )

#         # Ensure correct role
#         if phlebotomist.role != "PHLEBOTOMIST":
#             raise serializers.ValidationError(
#                 {
#                     "phlebotomist": "Selected user is not a phlebotomist."
#                 }
#             )

#         # Only one active assignment per booking
#         active_assignment = Assignment.objects.filter(
#             booking=booking,
#             status__in=[
#                 Assignment.Status.PENDING,
#                 Assignment.Status.ACCEPTED,
#                 Assignment.Status.EN_ROUTE,
#             ],
#         )

#         if self.instance:
#             active_assignment = active_assignment.exclude(
#                 pk=self.instance.pk
#             )

#         if active_assignment.exists():
#             raise serializers.ValidationError(
#                 {
#                     "booking": "This booking already has an active assignment."
#                 }
#             )

#         return data

from rest_framework import serializers

from .models import Assignment
from apps.bookings.models import Booking
from apps.users.models import User


class BookingMiniSerializer(serializers.ModelSerializer):
    class Meta:
        model = Booking
        fields = [
            "id",
            "latitude",
            "longitude",
            "collection_address",
            "scheduled_at",
        ]


# class UserMiniSerializer(serializers.ModelSerializer):
#     class Meta:
#         model = User
#         fields = [
#             "id",
#             "email",
#         ]

class UserMiniSerializer(serializers.ModelSerializer):
    phlebotomist_profile = serializers.SerializerMethodField()

    class Meta:
        model = User

        fields = [
            "id",
            "email",
            "phlebotomist_profile",
        ]

    def get_phlebotomist_profile(self, obj):
        profile = getattr(
            obj,
            "phlebotomist_profile",
            None,
        )

        if not profile:
            return None

        return {
            "home_address": profile.home_address,
            "home_latitude": profile.home_latitude,
            "home_longitude": profile.home_longitude,
        }


class AssignmentSerializer(serializers.ModelSerializer):
    # ---------- Write fields ----------
    booking = serializers.PrimaryKeyRelatedField(
        queryset=Booking.objects.all()
    )

    phlebotomist = serializers.PrimaryKeyRelatedField(
        queryset=User.objects.filter(role="PHLEBOTOMIST")
    )

    # ---------- Read fields ----------
    booking_details = BookingMiniSerializer(
        source="booking",
        read_only=True,
    )

    phlebotomist_details = UserMiniSerializer(
        source="phlebotomist",
        read_only=True,
    )

    class Meta:
        model = Assignment

        fields = [
            "id",
            "booking",
            "booking_details",
            "phlebotomist",
            "phlebotomist_details",
            "status",
            "notes",
            "lab",
            "assigned_at",
            "completed_at",
        ]

        read_only_fields = [
            "id",
            "lab",
            "assigned_at",
            "completed_at",
        ]

    def validate(self, data):
        request = self.context["request"]

        booking = data["booking"]
        phlebotomist = data["phlebotomist"]

        # Booking must belong to same lab
        if booking.lab_id != request.user.lab_id:
            raise serializers.ValidationError(
                {
                    "booking": "Booking must belong to your lab."
                }
            )

        # Phlebotomist must belong to same lab
        if phlebotomist.lab_id != request.user.lab_id:
            raise serializers.ValidationError(
                {
                    "phlebotomist": "Phlebotomist must belong to your lab."
                }
            )

        # Ensure correct role
        if phlebotomist.role != "PHLEBOTOMIST":
            raise serializers.ValidationError(
                {
                    "phlebotomist": "Selected user is not a phlebotomist."
                }
            )

        # Only one active assignment per booking
        active_assignment = Assignment.objects.filter(
            booking=booking,
            status__in=[
                Assignment.Status.PENDING,
                Assignment.Status.ACCEPTED,
                Assignment.Status.EN_ROUTE,
            ],
        )

        if self.instance:
            active_assignment = active_assignment.exclude(
                pk=self.instance.pk
            )

        if active_assignment.exists():
            raise serializers.ValidationError(
                {
                    "booking": "This booking already has an active assignment."
                }
            )

        return data