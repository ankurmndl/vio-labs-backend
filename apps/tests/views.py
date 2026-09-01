# # from rest_framework import viewsets
# # from rest_framework.permissions import IsAuthenticated
# # from .models import Test
# # from .serializers import TestSerializer

# # class TestViewSet(viewsets.ModelViewSet):
# #     serializer_class = TestSerializer
# #     permission_classes = [IsAuthenticated]
# #     filterset_fields = ["lab", "is_active", "sample_type"]
# #     search_fields = ["name", "code"]

# #     def get_queryset(self):
# #         user = self.request.user
# #         if user.is_superuser:
# #             return Test.objects.all()
# #         return Test.objects.filter(lab=user.lab)

# from rest_framework import viewsets
# from rest_framework.permissions import IsAuthenticated

# from .models import Test
# from .serializers import TestSerializer


# class TestViewSet(viewsets.ModelViewSet):
#     serializer_class = TestSerializer
#     permission_classes = [IsAuthenticated]

#     filterset_fields = ["lab", "is_active", "sample_type"]
#     search_fields = ["name", "code"]

#     def get_queryset(self):
#         user = self.request.user
#         if user.is_superuser:
#             return Test.objects.all()
#         return Test.objects.filter(lab=user.lab)

#     def perform_create(self, serializer):
#         serializer.save(lab=self.request.user.lab)

# FOR CSV IMport

import csv
import io

from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .models import Test
from .serializers import TestSerializer


class TestViewSet(viewsets.ModelViewSet):
    serializer_class = TestSerializer
    permission_classes = [IsAuthenticated]

    filterset_fields = ["lab", "is_active", "sample_type"]
    search_fields = ["name", "code"]

    def get_queryset(self):
        user = self.request.user

        if user.is_superuser:
            return Test.objects.all()

        return Test.objects.filter(lab=user.lab)

    def perform_create(self, serializer):
        serializer.save(lab=self.request.user.lab)

    @action(detail=False, methods=["post"], url_path="import-csv")
    def import_csv(self, request):
        """
        Upload and import tests from CSV.

        Required CSV columns:
        code,name,sample_type,requires_fasting,turnaround_hours,price
        """

        csv_file = request.FILES.get("file")

        if not csv_file:
            return Response(
                {
                    "error": "Please upload a CSV file using the 'file' field."
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        if not csv_file.name.lower().endswith(".csv"):
            return Response(
                {
                    "error": "Only CSV files are allowed."
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            decoded_file = csv_file.read().decode("utf-8-sig")
            reader = csv.DictReader(io.StringIO(decoded_file))
        except UnicodeDecodeError:
            return Response(
                {
                    "error": "Unable to read the CSV file. Please upload a UTF-8 CSV."
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        required_columns = {
            "code",
            "name",
            "sample_type",
            "requires_fasting",
            "turnaround_hours",
            "price",
        }

        if not reader.fieldnames:
            return Response(
                {
                    "error": "CSV file is empty or has no headers."
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        csv_columns = {
            column.strip()
            for column in reader.fieldnames
            if column
        }

        missing_columns = required_columns - csv_columns

        if missing_columns:
            return Response(
                {
                    "error": "CSV is missing required columns.",
                    "missing_columns": sorted(missing_columns),
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        lab = request.user.lab

        created_count = 0
        updated_count = 0
        skipped_count = 0
        errors = []

        for row_number, row in enumerate(reader, start=2):
            try:
                code = (row.get("code") or "").strip().upper()
                name = (row.get("name") or "").strip()
                sample_type = (row.get("sample_type") or "").strip()
                price = (row.get("price") or "").strip()
                turnaround_hours = (
                    row.get("turnaround_hours") or ""
                ).strip()
                fasting_value = (
                    row.get("requires_fasting") or ""
                ).strip().lower()

                # Essential fields
                if not code or not name:
                    errors.append({
                        "row": row_number,
                        "error": "Code and name are required."
                    })
                    skipped_count += 1
                    continue

                # Boolean conversion
                if fasting_value in ["true", "1", "yes"]:
                    requires_fasting = True
                elif fasting_value in ["false", "0", "no", ""]:
                    requires_fasting = False
                else:
                    errors.append({
                        "row": row_number,
                        "code": code,
                        "error": "requires_fasting must be true or false."
                    })
                    skipped_count += 1
                    continue

                # Turnaround conversion
                if turnaround_hours:
                    try:
                        turnaround_hours = int(turnaround_hours)
                    except ValueError:
                        errors.append({
                            "row": row_number,
                            "code": code,
                            "error": "turnaround_hours must be a whole number."
                        })
                        skipped_count += 1
                        continue
                else:
                    turnaround_hours = None

                # Price conversion
                if price:
                    try:
                        price = float(price)
                    except ValueError:
                        errors.append({
                            "row": row_number,
                            "code": code,
                            "error": "price must be a valid number."
                        })
                        skipped_count += 1
                        continue
                else:
                    price = None

                test, created = Test.objects.update_or_create(
                    lab=lab,
                    code=code,
                    defaults={
                        "name": name,
                        "sample_type": sample_type,
                        "requires_fasting": requires_fasting,
                        "turnaround_hours": turnaround_hours,
                        "price": price,
                        "is_active": True,
                    }
                )

                if created:
                    created_count += 1
                else:
                    updated_count += 1

            except Exception as e:
                errors.append({
                    "row": row_number,
                    "error": str(e)
                })
                skipped_count += 1

        return Response(
            {
                "message": "CSV import completed.",
                "created": created_count,
                "updated": updated_count,
                "skipped": skipped_count,
                "errors": errors,
            },
            status=status.HTTP_200_OK
        )