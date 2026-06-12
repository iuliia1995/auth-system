import requests

base_url = "http://127.0.0.1:8000/api"

# 1. Логинимся под пользователем anna@example.com (роль user)
login_data = {"email": "anna@example.com", "password": "anna123"}
resp = requests.post(f"{base_url}/login/", json=login_data)
if resp.status_code != 200:
    print("Ошибка логина:", resp.json())
    exit()
token = resp.json().get('access')
headers = {"Authorization": f"Bearer {token}"}
print("Логин успешен, токен получен\n")

# 2. Проверка прав: получение списка продуктов (ожидается 200, т.к. роль user имеет read_all на products)
print("1. GET /products/")
resp = requests.get(f"{base_url}/products/", headers=headers)
print(f"Статус: {resp.status_code}")
if resp.status_code == 200:
    print(f"Товары: {resp.json()}")
else:
    print(f"Ошибка: {resp.json()}")
print()

# 3. Проверка прав: получение списка заказов (ожидается 200, т.к. user имеет read на свои заказы)
print("2. GET /orders/")
resp = requests.get(f"{base_url}/orders/", headers=headers)
print(f"Статус: {resp.status_code}")
if resp.status_code == 200:
    print(f"Заказы: {resp.json()}")
else:
    print(f"Ошибка: {resp.json()}")
print()

# 4. Создание нового заказа (ожидается 201, т.к. user имеет create на orders)
print("3. POST /orders/ (создание)")
new_order = {"product_id": 1}
resp = requests.post(f"{base_url}/orders/", json=new_order, headers=headers)
print(f"Статус: {resp.status_code}")
if resp.status_code == 201:
    created_order = resp.json()
    print(f"Создан заказ: {created_order}")
    order_id = created_order['id']
else:
    print(f"Ошибка: {resp.json()}")
    order_id = None
print()

# 5. Обновление заказа (если создали)
if order_id:
    print(f"4. PUT /orders/{order_id}/ (обновление статуса)")
    update_data = {"status": "отправлен"}
    resp = requests.put(f"{base_url}/orders/{order_id}/", json=update_data, headers=headers)
    print(f"Статус: {resp.status_code}")
    if resp.status_code == 200:
        print(f"Обновлённый заказ: {resp.json()}")
    else:
        print(f"Ошибка: {resp.json()}")
    print()

# 6. Попытка доступа к API правил (должно быть 403, т.к. user не имеет прав на access_rules)
print("5. GET /rules/ (попытка доступа к правилам)")
resp = requests.get(f"{base_url}/rules/", headers=headers)
print(f"Статус: {resp.status_code}")
if resp.status_code == 403:
    print("Доступ запрещён (403) — правильно")
else:
    print(f"Неожиданный ответ: {resp.json()}")