from flask import Flask
from flask_cors import CORS
from flask_jwt_extended import JWTManager
import sys
import os

# 添加backend目录到Python路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 导入配置
from config.config import config

# 导入models模块中的db对象
from app.models import db

# 创建JWT扩展实例
jwt = JWTManager()

# 创建应用工厂
def create_app():
    app = Flask(__name__)
    
    # 配置
    app.config['SECRET_KEY'] = config.SECRET_KEY
    app.config['SQLALCHEMY_DATABASE_URI'] = config.DATABASE_URI
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['JWT_SECRET_KEY'] = config.JWT_SECRET_KEY
    
    # 初始化扩展
    CORS(app)  # 允许跨域请求
    db.init_app(app)
    jwt.init_app(app)
    
    # 注册蓝图
    from app.api import api_bp
    app.register_blueprint(api_bp)
    
    return app

# 创建应用实例
app = create_app()
