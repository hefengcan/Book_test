import requests
import json

def test_login(username, password):
    try:
        response = requests.post('http://localhost:5000/api/auth/login', 
                              json={'username': username, 'password': password})
        print(f"测试用户: {username}")
        print(f"密码: {password}")
        print(f"状态码: {response.status_code}")
        try:
            print(f"响应: {response.json()}")
        except:
            print(f"响应内容: {response.text}")
        print("-" * 50)
    except Exception as e:
        print(f"测试用户: {username}")
        print(f"错误: {str(e)}")
        print("-" * 50)

# 测试不同用户
test_login('admin', '123456')  # 正确的管理员密码
test_login('user01', '123456')
test_login('zhangsan', '123456')