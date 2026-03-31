import requests
import json

# 测试登录API
url = 'http://127.0.0.1:5002/api/auth/login'
data = {
    'username': 'admin',
    'password': '123456'
}

headers = {
    'Content-Type': 'application/json'
}

print('发送登录请求...')
try:
    response = requests.post(url, data=json.dumps(data), headers=headers)
    print(f'响应状态码: {response.status_code}')
    print(f'响应内容: {response.json()}')
except Exception as e:
    print(f'请求失败: {str(e)}')
