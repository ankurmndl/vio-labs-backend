# from rest_framework import serializers
# from .models import Test

# # class TestSerializer(serializers.ModelSerializer):
# #     class Meta:
# #         model = Test
# #         fields = "__all__"
# #         read_only_fields = ["id", "created_at", "updated_at"]

# class TestSerializer(serializers.ModelSerializer):
#     class Meta:
#         model = Test
#         fields = [
#             "id",
#             "lab",
#             "name",
#             "code",
#             "description",
#             "sample_type",
#             "turnaround_hours",
#             "price",
#             "is_active",
#             "created_at",
#             "updated_at",
#         ]

#         read_only_fields = [
#             "id",
#             "lab",
#             "created_at",
#             "updated_at",
#         ]

from rest_framework import serializers
from .models import Test


class TestSerializer(serializers.ModelSerializer):

    class Meta:
        model = Test
        fields = [
            "id",
            "lab",
            "name",
            "code",
            "description",
            "sample_type",
            "requires_fasting",
            "turnaround_hours",
            "price",
            "is_active",
            "created_at",
            "updated_at",
        ]

        read_only_fields = [
            "id",
            "lab",
            "created_at",
            "updated_at",
        ]

    def validate_code(self, value):
        code = value.strip().upper()

        request = self.context.get("request")

        if request and request.user.is_authenticated:
            lab = request.user.lab

            queryset = Test.objects.filter(
                lab=lab,
                code=code,
            )

            # Exclude the current object during update
            if self.instance:
                queryset = queryset.exclude(pk=self.instance.pk)

            if queryset.exists():
                raise serializers.ValidationError(
                    "A test with this code already exists for your lab."
                )

        return code