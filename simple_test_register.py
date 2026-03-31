import requests
import json

# 测试注册
print("Testing registration...")
url = "http://localhost:5000/api/auth/register"
data = {
    "username": "testuser3",
    "email": "testuser3@example.com", 
    "password": "Test1234",
    "phone": "13812345679"
}

response = requests.post(url, json=data)
print(f"Status: {response.status_code}")
print(f"Response: {response.json()}")

if response.status_code == 201:
    print("\nRegistration successful! Testing login...")
    login_url = "http://localhost:5000/api/auth/login"
    login_data = {"username": "testuser3", "password": "Test1234"}
    login_response = requests.post(login_url, json=login_data)
    print(f"Login status: {login_response.status_code}")
    if login_response.status_code == 200:
        print(f"User info: {login_response.json()['user']}")
    else:
        print(f"Login failed: {login_response.json()}")
