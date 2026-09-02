from django.urls import path

from .views import dashboard, lab_dashboard


urlpatterns = [
    path(
        "dashboard/",
        dashboard,
        name="platform-dashboard",
    ),

    path(
        "labs/<uuid:lab_id>/dashboard/",
        lab_dashboard,
        name="platform-lab-dashboard",
    ),
]