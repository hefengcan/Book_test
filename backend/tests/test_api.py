import requests
import json

response = requests.get('http://localhost:5000/api/books')
print('Status:', response.status_code)
data = response.json()
print('Total books:', len(data))
print('\nFirst book:')
print(json.dumps(data[0], indent=2, ensure_ascii=False))
