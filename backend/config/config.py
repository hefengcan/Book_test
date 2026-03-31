import os
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

class Config:
    """应用配置类"""
    # 数据库配置
    DATABASE_URI = os.getenv('DATABASE_URI', 'sqlite:///library.db')
    
    # JWT配置
    JWT_SECRET_KEY = os.getenv('JWT_SECRET_KEY', 'your-secret-key-change-in-production')
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
    
    # 应用配置
    FLASK_ENV = os.getenv('FLASK_ENV', 'development')
    DEBUG = os.getenv('DEBUG', 'True').lower() == 'true'
    
    # API配置
    API_BASE_URL = os.getenv('API_BASE_URL', 'http://localhost:5000/api')
    
    # 文件路径配置
    DATA_DIR = os.getenv('DATA_DIR', '../data')
    COVERS_DIR = os.getenv('COVERS_DIR', '../data/covers')
    GOODBOOKS_DIR = os.getenv('GOODBOOKS_DIR', '../data/goodbooks-10k')
    
    # Goodreads API配置
    GOODREADS_API_KEY = os.getenv('GOODREADS_API_KEY', '')
    GOODREADS_API_SECRET = os.getenv('GOODREADS_API_SECRET', '')
    
    # 前端配置
    FRONTEND_URL = os.getenv('FRONTEND_URL', 'http://localhost:8000')

# 创建配置实例
config = Config()
