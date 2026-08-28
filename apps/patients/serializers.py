from rest_framework import serializers
from .models import Patient


class PatientSerializer(serializers.ModelSerializer):

    class Meta:
        model = Patient

        fields = [
            "id",
            "first_name",
            "last_name",
            "date_of_birth",
            "gender",
            "phone",
            "email",
            "address",
            "external_id",
            "lab",
            "created_at",
            "updated_at",
        ]

        read_only_fields = [
            "id",
            "lab",
            "created_at",
            "updated_at",
        ]

    def validate_external_id(self, value):
        if not value:
            return value

        value = value.strip()

        request = self.context.get("request")

        if request and request.user.is_authenticated:
            lab = request.user.lab

            queryset = Patient.objects.filter(
                lab=lab,
                external_id=value,
            )

            # Allow the current patient to retain its own external ID
            if self.instance:
                queryset = queryset.exclude(
                    pk=self.instance.pk
                )

            if queryset.exists():
                raise serializers.ValidationError(
                    "A patient with this external ID already exists for your lab."
                )

        return value