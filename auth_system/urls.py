"""
URL configuration for auth_system project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from accounts.views import (
    RegisterView, LoginView, LogoutView, ProfileView, DeleteAccountView,
    RoleViewSet, BusinessElementViewSet, AccessRoleRuleViewSet,
    ProductsView, OrdersView, DashboardView
)

router = DefaultRouter()
router.register(r'roles', RoleViewSet)
router.register(r'elements', BusinessElementViewSet)
router.register(r'rules', AccessRoleRuleViewSet)

urlpatterns = [
    path('', DashboardView.as_view(), name='dashboard'), 
    path('admin/', admin.site.urls),
    path('api/register/', RegisterView.as_view(), name='register'),
    path('api/login/', LoginView.as_view(), name='login'),
    path('api/logout/', LogoutView.as_view(), name='logout'),
    path('api/profile/', ProfileView.as_view(), name='profile'),
    path('api/delete-account/', DeleteAccountView.as_view(), name='delete_account'),
    path('api/', include(router.urls)),
        path('api/products/', ProductsView.as_view(), name='products'),
    path('api/orders/', OrdersView.as_view(), name='orders_list'),
    path('api/orders/<int:pk>/', OrdersView.as_view(), name='orders_detail'),
]
