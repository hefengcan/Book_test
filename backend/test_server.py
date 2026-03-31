import http.server
import socketserver

PORT = 5002

class MyHandler(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.path == '/api/health':
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            self.wfile.write(b'{"status": "healthy"}')
        else:
            super().do_GET()

print(f'测试服务器启动在端口 {PORT}...')
with socketserver.TCPServer(("", PORT), MyHandler) as httpd:
    print(f'服务器运行在 http://localhost:{PORT}')
    httpd.serve_forever()
