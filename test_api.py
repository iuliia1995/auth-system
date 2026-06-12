import requests
import json

base_url = "http://127.0.0.1:8000/api"

# 1. Регистрация нового пользователя
print("=== Регистрация ===")
reg_data = {
    "email": "anna@example.com",
    "password": "anna123",
    "password2": "anna123",
    "first_name": "Anna",
    "last_name": "Ivanova"
}
response = requests.post(f"{base_url}/register/", json=reg_data)
print("Status:", response.status_code)
print("Response:", response.json())
print()

# 2. Логин
print("=== Логин ===")
login_data = {
    "email": "anna@example.com",
    "password": "anna123"
}
response = requests.post(f"{base_url}/login/", json=login_data)
print("Status:", response.status_code)
if response.status_code == 200:
    data = response.json()
    print("Access Token:", data.get('access')[:50] + "...")
    print("Refresh Token:", data.get('refresh')[:50] + "...")
    print("User:", data.get('user'))
    access_token = data.get('access')
else:
    print("Error:", response.json())
    access_token = None

# 3. Получение профиля (требует токен)
if access_token:
    print("\n=== Профиль ===")
    headers = {"Authorization": f"Bearer {access_token}"}
    response = requests.get(f"{base_url}/profile/", headers=headers)
    print("Status:", response.status_code)
    print("Profile:", response.json())