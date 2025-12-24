from rest_framework import permissions


class IsAdmin(permissions.BasePermission):
    """Проверка, что пользователь является администратором"""
    
    def has_permission(self, request, view):
        return (
            request.user and
            request.user.is_authenticated and
            request.user.is_admin()
        )


class IsStudent(permissions.BasePermission):
    """Проверка, что пользователь является студентом"""
    
    def has_permission(self, request, view):
        return (
            request.user and
            request.user.is_authenticated and
            request.user.is_student()
        )


