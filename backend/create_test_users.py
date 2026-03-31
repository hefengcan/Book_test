import os
import sys
from werkzeug.security import generate_password_hash

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# 导入应用和数据库
from app import app
from app.models import db, User

def create_test_users():
    """创建测试用户"""
    print("开始创建测试用户...")
    
    with app.app_context():
        # 检查是否已有用户
        existing_users = User.query.all()
        print(f"当前已有 {len(existing_users)} 个用户")
        
        # 定义要创建的用户
        test_users = [
            {"username": "user1", "email": "user1@example.com", "password": "123456", "role": "user"},
            {"username": "user2", "email": "user2@example.com", "password": "123456", "role": "user"},
            {"username": "user3", "email": "user3@example.com", "password": "123456", "role": "user"},
            {"username": "user4", "email": "user4@example.com", "password": "123456", "role": "user"},
            {"username": "user5", "email": "user5@example.com", "password": "123456", "role": "user"},
            {"username": "user6", "email": "user6@example.com", "password": "123456", "role": "user"},
            {"username": "user7", "email": "user7@example.com", "password": "123456", "role": "user"},
            {"username": "user8", "email": "user8@example.com", "password": "123456", "role": "user"},
            {"username": "user9", "email": "user9@example.com", "password": "123456", "role": "user"},
            {"username": "user10", "email": "user10@example.com", "password": "123456", "role": "user"},
        ]
        
        # 创建用户
        created_count = 0
        for user_data in test_users:
            # 检查用户是否已存在
            existing_user = User.query.filter_by(username=user_data["username"]).first()
            if not existing_user:
                new_user = User(
                    username=user_data["username"],
                    email=user_data["email"],
                    password=generate_password_hash(user_data["password"]),
                    role=user_data["role"],
                    status="active"
                )
                db.session.add(new_user)
                created_count += 1
        
        if created_count > 0:
            db.session.commit()
            print(f"成功创建 {created_count} 个测试用户")
        else:
            print("所有用户已存在，无需创建")
        
        # 显示最终用户列表
        final_users = User.query.all()
        print(f"\n最终用户列表 ({len(final_users)} 个):")
        for user in final_users:
            print(f"ID: {user.id}, 用户名: {user.username}, 角色: {user.role}")

if __name__ == '__main__':
    create_test_users()