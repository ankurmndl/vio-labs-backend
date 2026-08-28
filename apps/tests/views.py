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

from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated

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