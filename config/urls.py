from django.contrib import admin
from django.conf import settings
from django.conf.urls.static import static
from django.urls import path, include
# from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from apps.users.auth import MyTokenObtainPairView
from rest_framework_simplejwt.views import TokenRefreshView

urlpatterns = [
    path("admin/", admin.site.urls),
    # path("api/auth/login/", TokenObtainPairView.as_view(), name="token_obtain_pair"),
    path("api/auth/login/",MyTokenObtainPairView.as_view(),name="token_obtain_pair"),
    path("api/auth/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
    path("api/", include("apps.users.urls")),
    path("api/", include("apps.labs.urls")),
    path("api/", include("apps.patients.urls")),
    path("api/", include("apps.bookings.urls")),
    path("api/", include("apps.assignments.urls")),
    path("api/", include("apps.reports.urls")),
    path("api/", include("apps.tests.urls")),
    path("api/dispatch/", include("apps.dispatch.urls")),
    path("api/platform/", include("apps.platform_admin.urls")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
