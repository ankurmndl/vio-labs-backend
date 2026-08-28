
# # from rest_framework import serializers
# # from .models import Booking


# # class BookingSerializer(serializers.ModelSerializer):
    
# #     class Meta:
# #         model = Booking
# #         fields = "__all__"
# #         read_only_fields = ["id", "lab", "created_by", "created_at", "updated_at"]

# #     def validate(self, data):
# #         request = self.context["request"]
# #         patient = data.get("patient")

# #         # 🔒 Ensure patient belongs to same lab
# #         if patient.lab != request.user.lab:
# #             raise serializers.ValidationError("Patient must belong to your lab")

# #         return data


# # working model from here before changes #

# from rest_framework import serializers
# from .models import Booking
# from apps.tests.models import BookingTest, Test


# class BookingSerializer(serializers.ModelSerializer):
#     tests = serializers.ListField(
#         child=serializers.UUIDField(),
#         write_only=True,
#         required=False
#     )

#     class Meta:
#         model = Booking
#         fields = "__all__"
#         read_only_fields = ["id", "lab", "created_by", "created_at", "updated_at"]

#     def validate(self, data):
#         latitude = data.get("latitude")
#         longitude = data.get("longitude")
#         scheduled_at = data.get("scheduled_at")

#         # ✅ Location required
#         if latitude is None or longitude is None:
#             raise serializers.ValidationError("Location is required")

#         # 🔥 NEW: Appointment time required
#         if not scheduled_at:
#             raise serializers.ValidationError("Appointment time is required")

#         return data

#     def create(self, validated_data):
#         request = self.context["request"]
#         tests = validated_data.pop("tests", [])

#         booking = super().create(validated_data)

#         # 🔥 Validate & attach tests
#         for test_id in tests:
#             test = Test.objects.filter(id=test_id, lab=request.user.lab).first()

#             if not test:
#                 raise serializers.ValidationError(f"Invalid test: {test_id}")

#             BookingTest.objects.create(
#                 booking=booking,
#                 test=test
#             )

#         return booking

from django.db import transaction
from django.utils import timezone

from rest_framework import serializers

from .models import Booking
from apps.tests.models import BookingTest, Test


class BookingSerializer(serializers.ModelSerializer):
    tests = serializers.ListField(
        child=serializers.UUIDField(),
        write_only=True,
        required=True,
    )

    class Meta:
        model = Booking
        fields = [
            "id",
            "patient",
            "status",
            "priority",
            "scheduled_at",
            "collection_address",
            "notes",
            "latitude",
            "longitude",
            "location_source",
            "tests",
            "lab",
            "created_by",
            "created_at",
            "updated_at",
        ]

        read_only_fields = [
            "id",
            "lab",
            "created_by",
            "status",
            "created_at",
            "updated_at",
        ]

    def validate(self, data):
        request = self.context["request"]

        patient = data.get("patient")
        latitude = data.get("latitude")
        longitude = data.get("longitude")
        scheduled_at = data.get("scheduled_at")
        test_ids = data.get("tests", [])

        # Patient must belong to the logged-in user's lab
        if patient.lab_id != request.user.lab_id:
            raise serializers.ValidationError(
                {"patient": "Patient must belong to your lab."}
            )

        # At least one test is required
        if not test_ids:
            raise serializers.ValidationError(
                {"tests": "At least one test must be selected."}
            )

        # Duplicate tests are not allowed
        if len(test_ids) != len(set(test_ids)):
            raise serializers.ValidationError(
                {"tests": "Duplicate tests are not allowed."}
            )

        # Location required
        if latitude is None or longitude is None:
            raise serializers.ValidationError(
                "Location is required."
            )

        # Latitude validation
        if not (-90 <= latitude <= 90):
            raise serializers.ValidationError(
                {"latitude": "Latitude must be between -90 and 90."}
            )

        # Longitude validation
        if not (-180 <= longitude <= 180):
            raise serializers.ValidationError(
                {"longitude": "Longitude must be between -180 and 180."}
            )

        # Appointment time required
        if scheduled_at is None:
            raise serializers.ValidationError(
                {"scheduled_at": "Appointment time is required."}
            )

        # Appointment cannot be in the past
        if scheduled_at < timezone.now():
            raise serializers.ValidationError(
                {"scheduled_at": "Appointment time cannot be in the past."}
            )

        # Validate that all tests belong to the same lab
        valid_tests = Test.objects.filter(
            id__in=test_ids,
            lab=request.user.lab,
        )

        valid_ids = set(valid_tests.values_list("id", flat=True))

        invalid_ids = [
            str(test_id)
            for test_id in test_ids
            if test_id not in valid_ids
        ]

        if invalid_ids:
            raise serializers.ValidationError(
                {
                    "tests": [
                        f"Invalid test IDs: {', '.join(invalid_ids)}"
                    ]
                }
            )

        return data

    @transaction.atomic
    def create(self, validated_data):
        request = self.context["request"]

        test_ids = validated_data.pop("tests")

        booking = Booking.objects.create(
            **validated_data,
            lab=request.user.lab,
            created_by=request.user,
            status=Booking.Status.BOOKED,
        )

        tests = Test.objects.filter(
            id__in=test_ids,
            lab=request.user.lab,
        )

        BookingTest.objects.bulk_create(
            [
                BookingTest(
                    booking=booking,
                    test=test,
                )
                for test in tests
            ]
        )

        return booking