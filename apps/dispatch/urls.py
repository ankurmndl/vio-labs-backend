from django.urls import path
from .views import OptimizeDispatchView

urlpatterns = [
    path("optimize/", OptimizeDispatchView.as_view()),
]