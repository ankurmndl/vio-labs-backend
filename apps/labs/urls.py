# from rest_framework.routers import DefaultRouter
# from django.urls import path

# from .views import LabViewSet, DashboardStatsView

# router = DefaultRouter()
# router.register("labs", LabViewSet, basename="lab")

# urlpatterns = router.urls + [
#     path("dashboard-stats/", DashboardStatsView.as_view(), name="dashboard-stats"),
# ]

from django.urls import path
from rest_framework.routers import DefaultRouter

from .views import (
    LabViewSet,
    LabRegistrationView,
    DashboardStatsView,
    )

router = DefaultRouter()
router.register("labs", LabViewSet, basename="lab")

urlpatterns = [
    path(
    "labs/register/",
    LabRegistrationView.as_view(),
    name="lab-register",
    ),
    path(
    "dashboard-stats/",
    DashboardStatsView.as_view(),
    name="dashboard-stats",
    ),
    ] + router.urls
