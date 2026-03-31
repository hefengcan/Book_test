import sys
import os

# 添加backend目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# 导入应用
from app import app

if __name__ == '__main__':
    # 运行应用
    app.run(debug=True, port=5000)
