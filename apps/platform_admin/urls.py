from django.urls import path

from .views import dashboard, lab_dashboard, platform_users, platform_user_detail, platform_bookings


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

    path(
        "users/",
        platform_users,
        name="platform-users",
    ),

    path(
    "users/<uuid:user_id>/",
    platform_user_detail,
    name="platform-user-detail",
),

path(
    "bookings/",
    platform_bookings,
    name="platform-bookings",
),

]