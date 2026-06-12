from django.db import models
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.contrib.auth.hashers import make_password

# Менеджер для кастомного пользователя
class UserManager(BaseUserManager):
    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError('Email обязателен')
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        if password:
            user.password = make_password(password)  # используем make_password из hashers
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('is_active', True)
        return self.create_user(email, password, **extra_fields)

class User(AbstractBaseUser, PermissionsMixin):
    email = models.EmailField(unique=True)
    first_name = models.CharField(max_length=30, blank=True)
    last_name = models.CharField(max_length=30, blank=True)
    patronymic = models.CharField(max_length=30, blank=True)  # отчество
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = []

    objects = UserManager()

    def __str__(self):
        return self.email

# Модель роли (группы доступа)
class Role(models.Model):
    name = models.CharField(max_length=50, unique=True)
    description = models.TextField(blank=True)

    def __str__(self):
        return self.name

# Модель бизнес-элемента (ресурса)
class BusinessElement(models.Model):
    name = models.CharField(max_length=50, unique=True)  # например, "users", "products", "orders"
    description = models.TextField(blank=True)

    def __str__(self):
        return self.name

# Модель правил доступа для роли к элементу
class AccessRoleRule(models.Model):
    role = models.ForeignKey(Role, on_delete=models.CASCADE)
    element = models.ForeignKey(BusinessElement, on_delete=models.CASCADE)
    read_permission = models.BooleanField(default=False)          # читать свои
    read_all_permission = models.BooleanField(default=False)      # читать все
    create_permission = models.BooleanField(default=False)
    update_permission = models.BooleanField(default=False)        # изменять свои
    update_all_permission = models.BooleanField(default=False)    # изменять все
    delete_permission = models.BooleanField(default=False)        # удалять свои
    delete_all_permission = models.BooleanField(default=False)    # удалять все

    class Meta:
        unique_together = ('role', 'element')

    def __str__(self):
        return f"{self.role.name} -> {self.element.name}"

# Связь пользователя с ролью (один пользователь — одна роль)
class UserRole(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    role = models.ForeignKey(Role, on_delete=models.SET_NULL, null=True)

    def __str__(self):
        return f"{self.user.email} - {self.role.name if self.role else 'no role'}"