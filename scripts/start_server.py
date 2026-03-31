import http.server
import socketserver
import threading
import time
import os

PORT = 8000
# 前端目录路径
FRONTEND_DIR = 'smart_library_system/frontend'

class Handler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        # 自定义日志格式，避免过多输出
        pass

def start_server():
    # 切换到前端目录
    os.chdir(FRONTEND_DIR)
    
    with socketserver.TCPServer(("", PORT), Handler) as httpd:
        print(f"服务器启动在 http://localhost:{PORT}")
        print("可访问的页面:")
        print(f"- 登录/注册页面: http://localhost:{PORT}/index.html")
        print(f"- 登录页面: http://localhost:{PORT}/login.html")
        print(f"- 注册页面: http://localhost:{PORT}/register.html")
        print("按 Ctrl+C 停止服务器")
        httpd.serve_forever()

if __name__ == "__main__":
    start_server()
