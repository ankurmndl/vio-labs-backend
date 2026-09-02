# # from rest_framework import serializers
# # from .models import User
# # from django.contrib.auth.password_validation import validate_password

# # class UserSerializer(serializers.ModelSerializer):
# #     class Meta:
# #         model = User
# #         fields = [
# #             "id", "email", "first_name", "last_name", "phone",
# #             "role", "lab", "is_active", "created_at", "updated_at",
# #         ]
# #         read_only_fields = ["id", "created_at", "updated_at","role", "lab", "is_active"]


# # class UserCreateSerializer(serializers.ModelSerializer):
# #     # password = serializers.CharField(write_only=True, min_length=8)
# #     password = serializers.CharField(
# #     write_only=True,
# #     validators=[validate_password],
# # )

# #     class Meta:
# #         model = User
# #         fields = [
# #             "id", "email", "password", "first_name", "last_name",
# #             "phone", "role", "lab",
# #         ]
# #         read_only_fields = ["id"]

# #     def create(self, validated_data):
# #         return User.objects.create_user(**validated_data)

# from rest_framework import serializers
# from .models import User, PhlebotomistProfile
# from django.contrib.auth.password_validation import validate_password


# class PhlebotomistProfileSerializer(serializers.ModelSerializer):
#     class Meta:
#         model = PhlebotomistProfile
#         fields = [
#             "home_address",
#             "home_latitude",
#             "home_longitude",
#         ]


# class UserSerializer(serializers.ModelSerializer):

#     phlebotomist_profile = PhlebotomistProfileSerializer(
#         read_only=True
#     )

#     class Meta:
#         model = User

#         fields = [
#             "id",
#             "email",
#             "first_name",
#             "last_name",
#             "phone",
#             "role",
#             "lab",
#             "is_active",
#             "phlebotomist_profile",
#             "created_at",
#             "updated_at",
#         ]

#         read_only_fields = [
#             "id",
#             "created_at",
#             "updated_at",
#             "role",
#             "lab",
#             "is_active",
#             "phlebotomist_profile",
#         ]


# class UserCreateSerializer(serializers.ModelSerializer):

#     password = serializers.CharField(
#         write_only=True,
#         validators=[validate_password],
#     )

#     home_address = serializers.CharField(
#         write_only=True,
#         required=False,
#         allow_blank=True,
#     )

#     home_latitude = serializers.DecimalField(
#         write_only=True,
#         required=False,
#         allow_null=True,
#         max_digits=9,
#         decimal_places=6,
#     )

#     home_longitude = serializers.DecimalField(
#         write_only=True,
#         required=False,
#         allow_null=True,
#         max_digits=9,
#         decimal_places=6,
#     )

#     class Meta:
#         model = User

#         fields = [
#             "id",
#             "email",
#             "password",
#             "first_name",
#             "last_name",
#             "phone",
#             "role",
#             "lab",
#             "home_address",
#             "home_latitude",
#             "home_longitude",
#         ]

#         read_only_fields = [
#             "id",
#         ]

#     def create(self, validated_data):

#         home_address = validated_data.pop(
#             "home_address",
#             "",
#         )

#         home_latitude = validated_data.pop(
#             "home_latitude",
#             None,
#         )

#         home_longitude = validated_data.pop(
#             "home_longitude",
#             None,
#         )

#         user = User.objects.create_user(
#             **validated_data
#         )

#         if user.role == User.Role.PHLEBOTOMIST:

#             PhlebotomistProfile.objects.create(
#                 user=user,
#                 home_address=home_address,
#                 home_latitude=home_latitude,
#                 home_longitude=home_longitude,
#             )

#         return user

from rest_framework import serializers
from django.contrib.auth.password_validation import validate_password

from .models import User, PhlebotomistProfile


class PhlebotomistProfileSerializer(serializers.ModelSerializer):

    class Meta:
        model = PhlebotomistProfile

        fields = [
            "home_address",
            "home_latitude",
            "home_longitude",
        ]


class UserSerializer(serializers.ModelSerializer):

    phlebotomist_profile = PhlebotomistProfileSerializer(
        required=False,
        allow_null=True,
    )

    class Meta:
        model = User

        fields = [
            "id",
            "email",
            "first_name",
            "last_name",
            "phone",
            "role",
            "lab",
            "is_active",
            "phlebotomist_profile",
            "created_at",
            "updated_at",
        ]

        read_only_fields = [
            "id",
            "created_at",
            "updated_at",
            "role",
            "lab",
            "is_active",
        ]

    def update(self, instance, validated_data):

        profile_data = validated_data.pop(
            "phlebotomist_profile",
            None,
        )

        for attr, value in validated_data.items():
            setattr(instance, attr, value)

        instance.save()

        if (
            instance.role == User.Role.PHLEBOTOMIST
            and profile_data is not None
        ):
            PhlebotomistProfile.objects.update_or_create(
                user=instance,
                defaults=profile_data,
            )

        return instance


class UserCreateSerializer(serializers.ModelSerializer):

    password = serializers.CharField(
        write_only=True,
        validators=[validate_password],
    )

    home_address = serializers.CharField(
        write_only=True,
        required=False,
        allow_blank=True,
    )

    home_latitude = serializers.DecimalField(
        write_only=True,
        required=False,
        allow_null=True,
        max_digits=9,
        decimal_places=6,
    )

    home_longitude = serializers.DecimalField(
        write_only=True,
        required=False,
        allow_null=True,
        max_digits=9,
        decimal_places=6,
    )

    class Meta:
        model = User

        fields = [
            "id",
            "email",
            "password",
            "first_name",
            "last_name",
            "phone",
            "role",
            "lab",
            "home_address",
            "is_superuser",
            "home_latitude",
            "home_longitude",
        ]

        read_only_fields = [
            "id",
            "is_superuser",
        ]

    def create(self, validated_data):

        home_address = validated_data.pop(
            "home_address",
            "",
        )

        home_latitude = validated_data.pop(
            "home_latitude",
            None,
        )

        home_longitude = validated_data.pop(
            "home_longitude",
            None,
        )

        user = User.objects.create_user(
            **validated_data
        )

        if user.role == User.Role.PHLEBOTOMIST:

            PhlebotomistProfile.objects.create(
                user=user,
                home_address=home_address,
                home_latitude=home_latitude,
                home_longitude=home_longitude,
            )

        return user