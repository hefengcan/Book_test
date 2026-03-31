import http.server
import socketserver
import os
import logging

PORT = 8083

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# 确保服务器运行在frontend目录下
current_dir = os.path.dirname(os.path.abspath(__file__))
os.chdir(current_dir)
logger.info(f"服务器运行目录: {os.getcwd()}")
logger.info(f"目录内容: {os.listdir('.')}")

class StaticHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        # 自定义日志格式
        logger.info(f"{self.client_address[0]} - {format % args}")
    
    def end_headers(self):
        # 添加CORS头
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        super().end_headers()

if __name__ == '__main__':
    try:
        with socketserver.TCPServer(("", PORT), StaticHandler) as httpd:
            logger.info(f"静态文件服务器运行在 http://localhost:{PORT}")
            logger.info("提供的文件:")
            files_to_check = ['views/index.html', 'views/login.html', 'views/register.html', 'js/app.js', 'public/css/style.css']
            for file in files_to_check:
                if os.path.exists(file):
                    logger.info(f"✓ {file} - 存在")
                else:
                    logger.warning(f"✗ {file} - 不存在")
            logger.info("服务器开始监听...")
            httpd.serve_forever()
    except Exception as e:
        logger.error(f"服务器启动失败: {e}")
        raise