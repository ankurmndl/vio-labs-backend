# from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
# from rest_framework_simplejwt.views import TokenObtainPairView
# from rest_framework.exceptions import AuthenticationFailed

# from .throttles import LoginThrottle


# class MyTokenObtainPairSerializer(TokenObtainPairSerializer):
#     """
#     Custom JWT serializer.
#     Gives a generic login error and allows future customization.
#     """

#     default_error_messages = {
#         "no_active_account": "Invalid email or password."
#     }

#     @classmethod
#     def get_token(cls, user):
#         token = super().get_token(user)

#         # Optional future custom claims
#         token["role"] = user.role
#         token["lab_id"] = str(user.lab_id) if user.lab_id else None

#         return token


# class MyTokenObtainPairView(TokenObtainPairView):
#     serializer_class = MyTokenObtainPairSerializer
#     throttle_classes = [LoginThrottle]

from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from rest_framework_simplejwt.views import TokenObtainPairView

from .throttles import LoginThrottle


class MyTokenObtainPairSerializer(TokenObtainPairSerializer):
    """
    Custom JWT serializer for ViO Labs.
    """

    default_error_messages = {
        "no_active_account": "Invalid email or password."
    }

    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)

        token["role"] = user.role
        token["lab_id"] = str(user.lab_id) if user.lab_id else None
        token["is_superuser"] = user.is_superuser

        return token

    def validate(self, attrs):
        data = super().validate(attrs)

        user = self.user

        data["user"] = {
            "id": str(user.id),
            "email": user.email,
            "first_name": user.first_name,
            "last_name": user.last_name,
            "role": user.role,
            "lab": str(user.lab_id) if user.lab_id else None,
            "is_superuser": user.is_superuser,
        }

        return data


class MyTokenObtainPairView(TokenObtainPairView):
    serializer_class = MyTokenObtainPairSerializer
    throttle_classes = [LoginThrottle]