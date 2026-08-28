from rest_framework.permissions import BasePermission


class IsLabAdmin(BasePermission):
    """Only LAB_ADMIN users."""
    def has_permission(self, request, view):
        return (
            request.user.is_authenticated
            and request.user.role == "LAB_ADMIN"
        )


class IsSameLabOrAdmin(BasePermission):
    """User belongs to the same lab as the object, or is superuser."""
    def has_object_permission(self, request, view, obj):
        if request.user.is_superuser:
            return True
        obj_lab = getattr(obj, "lab", getattr(obj, "lab_id", None))
        return request.user.lab_id == obj_lab if obj_lab else False
