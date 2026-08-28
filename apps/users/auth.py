from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from rest_framework_simplejwt.views import TokenObtainPairView
from rest_framework.exceptions import AuthenticationFailed

from .throttles import LoginThrottle


class MyTokenObtainPairSerializer(TokenObtainPairSerializer):
    """
    Custom JWT serializer.
    Gives a generic login error and allows future customization.
    """

    default_error_messages = {
        "no_active_account": "Invalid email or password."
    }

    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)

        # Optional future custom claims
        token["role"] = user.role
        token["lab_id"] = str(user.lab_id) if user.lab_id else None

        return token


class MyTokenObtainPairView(TokenObtainPairView):
    serializer_class = MyTokenObtainPairSerializer
    throttle_classes = [LoginThrottle]