import requests

try:
    # Test register
    print("1. Testing register...")
    reg_response = requests.post(
        'http://localhost:5000/api/auth/register',
        json={
            'username': 'testuser4',
            'email': 'testuser4@example.com',
            'password': 'Test1234',
            'phone': '13812345680'
        }
    )
    print(f"Register status: {reg_response.status_code}")
    print(f"Register response: {reg_response.text}")
    
    if reg_response.status_code == 201:
        # Test login
        print("\n2. Testing login...")
        login_response = requests.post(
            'http://localhost:5000/api/auth/login',
            json={
                'username': 'testuser4',
                'password': 'Test1234'
            }
        )
        print(f"Login status: {login_response.status_code}")
        print(f"Login response: {login_response.text}")
        
    # Health check
    print("\n3. Testing health check...")
    health_response = requests.get('http://localhost:5000/api/health')
    print(f"Health status: {health_response.status_code}")
    print(f"Health response: {health_response.text}")
    
except Exception as e:
    print(f"Error: {e}")
