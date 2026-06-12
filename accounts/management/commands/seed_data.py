from django.core.management.base import BaseCommand
from accounts.models import Role, BusinessElement, AccessRoleRule

class Command(BaseCommand):
    help = 'Заполняет базу тестовыми данными (роли, элементы, права)'

    def handle(self, *args, **options):
        # Создаём роли
        roles_data = ['admin', 'user', 'guest']
        roles = {}
        for role_name in roles_data:
            role, created = Role.objects.get_or_create(name=role_name)
            roles[role_name] = role
            self.stdout.write(f'Роль "{role_name}" {"создана" if created else "уже существует"}')

        # Создаём бизнес-элементы
        elements_data = ['users', 'products', 'orders', 'access_rules']
        elements = {}
        for elem_name in elements_data:
            elem, created = BusinessElement.objects.get_or_create(name=elem_name)
            elements[elem_name] = elem
            self.stdout.write(f'Элемент "{elem_name}" {"создан" if created else "уже существует"}')

        # Правила доступа (по умолчанию все права выключены)
        # Заполним их для демонстрации:
        rules = [
            # Админ имеет все права на всё
            ('admin', 'users', True, True, True, True, True, True, True),
            ('admin', 'products', True, True, True, True, True, True, True),
            ('admin', 'orders', True, True, True, True, True, True, True),
            ('admin', 'access_rules', True, True, True, True, True, True, True),
            
            # Обычный пользователь: читает и редактирует только свои данные, может создавать заказы, читать товары
            ('user', 'users', True, False, False, True, False, False, False),   # читать свои, обновлять свои
            ('user', 'products', True, True, False, False, False, False, False), # читать все товары
            ('user', 'orders', True, False, True, True, False, False, False),    # читать свои, создавать, обновлять свои
            ('user', 'access_rules', False, False, False, False, False, False, False), # нет доступа
            
            # Гость: только читать товары
            ('guest', 'users', False, False, False, False, False, False, False),
            ('guest', 'products', True, True, False, False, False, False, False), # читать все товары
            ('guest', 'orders', False, False, False, False, False, False, False),
            ('guest', 'access_rules', False, False, False, False, False, False, False),
        ]
        
        for role_name, elem_name, read, read_all, create, update, update_all, delete, delete_all in rules:
            role = roles[role_name]
            elem = elements[elem_name]
            rule, created = AccessRoleRule.objects.get_or_create(
                role=role,
                element=elem,
                defaults={
                    'read_permission': read,
                    'read_all_permission': read_all,
                    'create_permission': create,
                    'update_permission': update,
                    'update_all_permission': update_all,
                    'delete_permission': delete,
                    'delete_all_permission': delete_all,
                }
            )
            if not created:
                # Обновим существующее правило, если нужно
                rule.read_permission = read
                rule.read_all_permission = read_all
                rule.create_permission = create
                rule.update_permission = update
                rule.update_all_permission = update_all
                rule.delete_permission = delete
                rule.delete_all_permission = delete_all
                rule.save()
            self.stdout.write(f'Правило для {role_name} -> {elem_name} {"обновлено" if not created else "создано"}')
        
        self.stdout.write(self.style.SUCCESS('База данных успешно заполнена тестовыми данными!'))