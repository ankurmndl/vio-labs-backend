from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated
from rest_framework.parsers import MultiPartParser, FormParser
from .models import Report
from .serializers import ReportSerializer

class ReportViewSet(viewsets.ModelViewSet):
    serializer_class = ReportSerializer
    permission_classes = [IsAuthenticated]
    parser_classes = [MultiPartParser, FormParser]
    filterset_fields = ["booking", "source"]

    def get_queryset(self):
        user = self.request.user
        if user.is_superuser:
            return Report.objects.select_related("booking", "uploaded_by").all()
        return Report.objects.select_related("booking", "uploaded_by").filter(
            booking__lab=user.lab
        )

    def perform_create(self, serializer):
        report = serializer.save(uploaded_by=self.request.user)

        booking = report.booking

        # Only update if not already completed
        if booking.status not in ["COMPLETED"]:
            booking.status = "REPORT_READY"
            booking.save(update_fields=["status"])
