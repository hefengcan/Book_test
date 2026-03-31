import os
from dotenv import load_dotenv
from flask import jsonify

# 加载环境变量
load_dotenv()

# 导入应用、数据库和JWT
from app import app, db, jwt

# 打印数据库URI和应用根目录
print(f"数据库URI: {app.config['SQLALCHEMY_DATABASE_URI']}")
print(f"应用根目录: {app.root_path}")

# 导入模型
from app.models import User, Book, BorrowRecord

# 数据库初始化已经在app/__init__.py中完成

# API蓝图已经在app/__init__.py中注册，不需要重复注册

# 健康检查
@app.route('/api/health', methods=['GET'])
def health_check():
    return jsonify({'status': 'healthy'})

if __name__ == '__main__':
    print("\n=======================================")
    print("后端服务启动成功！")
    print("前端访问链接：")
    print("=======================================")
    print("- 数据可视化大屏: http://localhost:8082/index.html")
    print("- 登录/注册页面: http://localhost:8082/login.html")
    print("=======================================")
    print("后端API服务运行在: http://localhost:5000")
    print("=======================================")
    
    app.run(debug=True, port=5000)
