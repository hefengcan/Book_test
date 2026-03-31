from flask import Flask, jsonify

app = Flask(__name__)

@app.route('/api/health', methods=['GET'])
def health_check():
    return jsonify({'status': 'healthy'})

@app.route('/api/auth/login', methods=['POST'])
def login():
    return jsonify({
        'access_token': 'test_token',
        'user': {
            'id': 1,
            'username': 'admin',
            'email': 'admin@example.com',
            'role': 'admin'
        }
    })

if __name__ == '__main__':
    print('测试Flask应用启动...')
    app.run(debug=True, port=5001)
