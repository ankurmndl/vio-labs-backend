# # from rest_framework import serializers
# # from .models import Lab

# # # class LabSerializer(serializers.ModelSerializer):
# # #     class Meta:
# # #         model = Lab
# # #         fields = "__all__"
# # #         read_only_fields = ["id", "created_at", "updated_at"]

# # class LabSerializer(serializers.ModelSerializer):

# #     def validate_code(self, value):
# #         return value.strip().upper()
    
# #     class Meta:
# #         model = Lab
# #         fields = [
# #             "id",
# #             "name",
# #             "code",
# #             "address",
# #             "phone",
# #             "email",
# #             "latitude",
# #             "longitude",
# #             "is_active",
# #             "created_at",
# #             "updated_at",
# #         ]

# #         read_only_fields = [
# #             "id",
# #             "created_at",
# #             "updated_at",
# #         ]

# from django.db import transaction
# from rest_framework import serializers

# from .models import Lab
# from apps.users.models import User

# class LabSerializer(serializers.ModelSerializer):

#     def validate_code(self, value):
#         return value.strip().upper()

#     class Meta:
#         model = Lab
#         fields = [
#             "id",
#             "name",
#             "code",
#             "address",
#             "phone",
#             "email",
#             "latitude",
#             "longitude",
#             "dispatch_start_time",
#             "fasting_latest_time",
#             "is_active",
#             "created_at",
#             "updated_at",
#         ]

#         read_only_fields = [
#             "id",
#             "created_at",
#             "updated_at",
#         ]

# class LabRegistrationSerializer(serializers.Serializer):
#     # -------------------------
#     # LAB DETAILS
#     # -------------------------
#     name = serializers.CharField(max_length=255)
#     code = serializers.CharField(max_length=50)
#     address = serializers.CharField(required=False, allow_blank=True)
#     lab_phone = serializers.CharField(
#     max_length=20,
#     required=False,
#     allow_blank=True,
#     )
#     lab_email = serializers.EmailField(
#     required=False,
#     allow_blank=True,
#     )
#     latitude = serializers.FloatField(
#         required=False,
#         allow_null=True,
#     )
#     longitude = serializers.FloatField(
#         required=False,
#         allow_null=True,
#     )

# # -------------------------
# # FIRST LAB ADMIN
# # -------------------------
#     first_name = serializers.CharField(
#         max_length=150,
#         required=False,
#         allow_blank=True,
#     )
#     last_name = serializers.CharField(
#         max_length=150,
#         required=False,
#         allow_blank=True,
#     )
#     email = serializers.EmailField()
#     phone = serializers.CharField(
#         max_length=20,
#         required=False,
#         allow_blank=True,
#     )

#     password = serializers.CharField(
#         write_only=True,
#         min_length=8,
#     )

# # -------------------------
# # VALIDATION
# # -------------------------
#     def validate_code(self, value):
#         value = value.strip().upper()

#         if Lab.objects.filter(code__iexact=value).exists():
#             raise serializers.ValidationError(
#                 "A laboratory with this code already exists."
#             )

#         return value

#     def validate_email(self, value):
#         value = value.strip().lower()

#         if User.objects.filter(email__iexact=value).exists():
#             raise serializers.ValidationError(
#                 "A user with this email already exists."
#             )

#         return value

# # -------------------------
# # CREATE LAB + ADMIN
# # -------------------------
#     @transaction.atomic
#     def create(self, validated_data):

#         lab = Lab.objects.create(
#             name=validated_data["name"].strip(),
#             code=validated_data["code"],
#             address=validated_data.get("address", ""),
#             phone=validated_data.get("lab_phone", ""),
#             email=validated_data.get("lab_email", ""),
#             latitude=validated_data.get("latitude"),
#             longitude=validated_data.get("longitude"),
#         )

#         user = User.objects.create_user(
#             email=validated_data["email"],
#             password=validated_data["password"],
#             first_name=validated_data.get("first_name", ""),
#             last_name=validated_data.get("last_name", ""),
#             phone=validated_data.get("phone", ""),
#             role=User.Role.LAB_ADMIN,
#             lab=lab,
#             is_active=True,
#         )

#         return {
#             "lab": lab,
#             "user": user,
#         }

from django.db import transaction
from rest_framework import serializers

from .models import Lab
from apps.users.models import User


class LabSerializer(serializers.ModelSerializer):

    def validate_code(self, value):
        return value.strip().upper()

    class Meta:
        model = Lab

        fields = [
            "id",
            "name",
            "code",
            "address",
            "phone",
            "email",
            "latitude",
            "longitude",
            "dispatch_start_time",
            "fasting_latest_time",
            "is_active",
            "created_at",
            "updated_at",
        ]

        read_only_fields = [
            "id",
            "created_at",
            "updated_at",
        ]


class LabRegistrationSerializer(serializers.Serializer):

    # LAB DETAILS
    name = serializers.CharField(max_length=255)
    # code = serializers.CharField(max_length=50)

    address = serializers.CharField(
        required=False,
        allow_blank=True,
    )

    lab_phone = serializers.CharField(
        max_length=20,
        required=False,
        allow_blank=True,
    )

    lab_email = serializers.EmailField(
        required=False,
        allow_blank=True,
    )

    latitude = serializers.FloatField(
        required=False,
        allow_null=True,
    )

    longitude = serializers.FloatField(
        required=False,
        allow_null=True,
    )

    # FIRST LAB ADMIN
    first_name = serializers.CharField(
        max_length=150,
        required=False,
        allow_blank=True,
    )

    last_name = serializers.CharField(
        max_length=150,
        required=False,
        allow_blank=True,
    )

    email = serializers.EmailField()

    phone = serializers.CharField(
        max_length=20,
        required=False,
        allow_blank=True,
    )

    password = serializers.CharField(
        write_only=True,
        min_length=8,
    )

    def validate_code(self, value):
        value = value.strip().upper()

        if Lab.objects.filter(
            code__iexact=value
        ).exists():
            raise serializers.ValidationError(
                "A laboratory with this code already exists."
            )

        return value

    def validate_email(self, value):
        value = value.strip().lower()

        if User.objects.filter(
            email__iexact=value
        ).exists():
            raise serializers.ValidationError(
                "A user with this email already exists."
            )

        return value

    @transaction.atomic
    def create(self, validated_data):

        lab = Lab.objects.create(
            name=validated_data["name"].strip(),
            code=validated_data["code"],
            address=validated_data.get(
                "address",
                "",
            ),
            phone=validated_data.get(
                "lab_phone",
                "",
            ),
            email=validated_data.get(
                "lab_email",
                "",
            ),
            latitude=validated_data.get(
                "latitude"
            ),
            longitude=validated_data.get(
                "longitude"
            ),
        )

        user = User.objects.create_user(
            email=validated_data["email"],
            password=validated_data["password"],
            first_name=validated_data.get(
                "first_name",
                "",
            ),
            last_name=validated_data.get(
                "last_name",
                "",
            ),
            phone=validated_data.get(
                "phone",
                "",
            ),
            role=User.Role.LAB_ADMIN,
            lab=lab,
            is_active=True,
        )

        return {
            "lab": lab,
            "user": user,
        }