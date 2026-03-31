import requests

r = requests.post(
    'http://localhost:5000/api/auth/login',
    json={'username': 'testuser6', 'password': 'Test1234'}
)

open('result.txt', 'w').write(str(r.status_code) + '\n' + r.text)
print('Done')
