import http.server
import socketserver
import json
from urllib.parse import urlparse, parse_qs

PORT = 8081

class AuthHandler(http.server.SimpleHTTPRequestHandler):
    def do_POST(self):
        content_length = int(self.headers['Content-Length'])
        post_data = self.rfile.read(content_length).decode('utf-8')
        
        # 解析JSON数据
        try:
            data = json.loads(post_data)
            username = data.get('username')
            password = data.get('password')
            
            # 模拟登录验证
            if username == 'admin' and password == 'admin123':
                # 登录成功 - 管理员
                response = {
                    'success': True,
                    'user': {
                        'id': 1,
                        'username': 'admin',
                        'email': 'admin@example.com',
                        'role': 'admin'
                    }
                }
                self.send_response(200)
            elif username == 'user' and password == 'user123':
                # 登录成功 - 普通用户
                response = {
                    'success': True,
                    'user': {
                        'id': 2,
                        'username': 'user',
                        'email': 'user@example.com',
                        'role': 'user'
                    }
                }
                self.send_response(200)
            else:
                # 登录失败
                response = {
                    'success': False,
                    'message': '用户名或密码错误'
                }
                self.send_response(401)
        except Exception as e:
            response = {
                'success': False,
                'message': '登录失败'
            }
            self.send_response(500)
        
        # 发送响应
        self.send_header('Content-type', 'application/json')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()
        
        # 发送JSON响应
        self.wfile.write(json.dumps(response).encode('utf-8'))
    
    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()

if __name__ == '__main__':
    with socketserver.TCPServer(("", PORT), AuthHandler) as httpd:
        print(f"认证服务器运行在 http://localhost:{PORT}")
        print("支持的API:")
        print("- POST /users/login/ - 用户登录")
        httpd.serve_forever()