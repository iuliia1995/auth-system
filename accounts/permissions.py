from .models import UserRole, AccessRoleRule, BusinessElement
from rest_framework.permissions import BasePermission

def get_user_role(user):
    """Возвращает роль пользователя (объект Role) или None"""
    try:
        user_role = UserRole.objects.get(user=user)
        return user_role.role
    except UserRole.DoesNotExist:
        return None

def check_permission(user, element_name, action):
    """
    Проверяет, есть ли у пользователя право на действие с элементом.
    action: 'read', 'read_all', 'create', 'update', 'update_all', 'delete', 'delete_all'
    Возвращает True/False
    """
    if not user or not user.is_authenticated or not user.is_active:
        return False
    
    role = get_user_role(user)
    if not role:
        return False
    
    try:
        element = BusinessElement.objects.get(name=element_name)
        rule = AccessRoleRule.objects.get(role=role, element=element)
    except (BusinessElement.DoesNotExist, AccessRoleRule.DoesNotExist):
        return False
    
    # Сопоставляем action с полями модели
    perm_map = {
        'read': rule.read_permission,
        'read_all': rule.read_all_permission,
        'create': rule.create_permission,
        'update': rule.update_permission,
        'update_all': rule.update_all_permission,
        'delete': rule.delete_permission,
        'delete_all': rule.delete_all_permission,
    }
    return perm_map.get(action, False)

# Новый permission класс для проверки роли администратора
class IsAdminUserByRole(BasePermission):
    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        try:
            user_role = UserRole.objects.get(user=request.user)
            return user_role.role.name == 'admin'
        except UserRole.DoesNotExist:
            return False