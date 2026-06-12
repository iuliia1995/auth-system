from rest_framework import viewsets, generics, status
from rest_framework.permissions import IsAuthenticated, AllowAny, IsAdminUser
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import authenticate
from .models import User, UserRole, AccessRoleRule, BusinessElement, Role
from .serializers import UserSerializer, RoleSerializer, BusinessElementSerializer, AccessRoleRuleSerializer
from .permissions import check_permission

# Регистрация
class RegisterView(generics.CreateAPIView):
    serializer_class = UserSerializer
    permission_classes = [AllowAny]

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        try:
            default_role = Role.objects.get(name='user')
            UserRole.objects.get_or_create(user=user, role=default_role)
        except Role.DoesNotExist:
            pass
        return Response({
            'user': UserSerializer(user).data,
            'message': 'Пользователь успешно зарегистрирован'
        }, status=status.HTTP_201_CREATED)

# Логин
class LoginView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        email = request.data.get('email')
        password = request.data.get('password')
        user = authenticate(request, username=email, password=password)
        if user is not None and user.is_active:
            refresh = RefreshToken.for_user(user)
            return Response({
                'refresh': str(refresh),
                'access': str(refresh.access_token),
                'user': UserSerializer(user).data
            })
        return Response({'error': 'Неверные учетные данные'}, status=status.HTTP_401_UNAUTHORIZED)

# Логаут
class LogoutView(APIView):
    permission_classes = [IsAuthenticated]
    def post(self, request):
        return Response({'message': 'Выход выполнен'})

# Профиль
class ProfileView(generics.RetrieveUpdateAPIView):
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        return self.request.user

# Удаление аккаунта
class DeleteAccountView(APIView):
    permission_classes = [IsAuthenticated]

    def delete(self, request):
        user = request.user
        user.is_active = False
        user.save()
        return Response({'message': 'Аккаунт удален (деактивирован)'})

# ViewSet для ролей — только для администраторов (по флагу is_staff/is_superuser)
class RoleViewSet(viewsets.ModelViewSet):
    queryset = Role.objects.all()
    serializer_class = RoleSerializer
    permission_classes = [IsAdminUser]

# ViewSet для бизнес-элементов — только для администраторов
class BusinessElementViewSet(viewsets.ModelViewSet):
    queryset = BusinessElement.objects.all()
    serializer_class = BusinessElementSerializer
    permission_classes = [IsAdminUser]

# ViewSet для правил доступа — только для администраторов
class AccessRoleRuleViewSet(viewsets.ModelViewSet):
    queryset = AccessRoleRule.objects.all()
    serializer_class = AccessRoleRuleSerializer
    permission_classes = [IsAdminUser]

# Мок-данные
MOCK_PRODUCTS = [
    {"id": 1, "name": "Ноутбук", "price": 50000},
    {"id": 2, "name": "Мышь", "price": 1500},
    {"id": 3, "name": "Клавиатура", "price": 3000},
]

MOCK_ORDERS = [
    {"id": 1, "user_id": 1, "product_id": 1, "status": "новый"},
    {"id": 2, "user_id": 2, "product_id": 2, "status": "отправлен"},
]

def get_owned_objects(objects_list, user_id, owner_field='user_id'):
    return [obj for obj in objects_list if obj.get(owner_field) == user_id]

class ProductsView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        if check_permission(request.user, 'products', 'read_all'):
            return Response(MOCK_PRODUCTS)
        elif check_permission(request.user, 'products', 'read'):
            return Response([])
        else:
            return Response({"detail": "Forbidden"}, status=status.HTTP_403_FORBIDDEN)

class OrdersView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        if check_permission(request.user, 'orders', 'read_all'):
            return Response(MOCK_ORDERS)
        elif check_permission(request.user, 'orders', 'read'):
            user_orders = get_owned_objects(MOCK_ORDERS, request.user.id)
            return Response(user_orders)
        else:
            return Response({"detail": "Forbidden"}, status=status.HTTP_403_FORBIDDEN)

    def post(self, request):
        if not check_permission(request.user, 'orders', 'create'):
            return Response({"detail": "Forbidden"}, status=status.HTTP_403_FORBIDDEN)
        new_id = max([o['id'] for o in MOCK_ORDERS]) + 1 if MOCK_ORDERS else 1
        new_order = {
            "id": new_id,
            "user_id": request.user.id,
            "product_id": request.data.get('product_id'),
            "status": "новый"
        }
        MOCK_ORDERS.append(new_order)
        return Response(new_order, status=status.HTTP_201_CREATED)

    def put(self, request, pk):
        order = next((o for o in MOCK_ORDERS if o['id'] == pk), None)
        if not order:
            return Response({"detail": "Not found"}, status=status.HTTP_404_NOT_FOUND)
        can_update_all = check_permission(request.user, 'orders', 'update_all')
        can_update_own = check_permission(request.user, 'orders', 'update')
        if can_update_all or (can_update_own and order['user_id'] == request.user.id):
            order['status'] = request.data.get('status', order['status'])
            order['product_id'] = request.data.get('product_id', order['product_id'])
            return Response(order)
        else:
            return Response({"detail": "Forbidden"}, status=status.HTTP_403_FORBIDDEN)

    def delete(self, request, pk):
        order = next((o for o in MOCK_ORDERS if o['id'] == pk), None)
        if not order:
            return Response({"detail": "Not found"}, status=status.HTTP_404_NOT_FOUND)
        can_delete_all = check_permission(request.user, 'orders', 'delete_all')
        can_delete_own = check_permission(request.user, 'orders', 'delete')
        if can_delete_all or (can_delete_own and order['user_id'] == request.user.id):
            MOCK_ORDERS.remove(order)
            return Response(status=status.HTTP_204_NO_CONTENT)
        else:
            return Response({"detail": "Forbidden"}, status=status.HTTP_403_FORBIDDEN)
        
from django.shortcuts import render

class DashboardView(APIView):
    permission_classes = [AllowAny]  # страница доступна без токена, но API-вызовы внутри неё требуют токен
    
    def get(self, request):
        return render(request, 'accounts/dashboard.html')        