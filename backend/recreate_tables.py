import os
import sys

# 添加backend目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app import create_app, db
from app.models import User, Book, BorrowRecord

print("开始重建数据库表结构...")

# 创建应用实例
app = create_app()

with app.app_context():
    # 删除所有表
    print("删除所有表...")
    db.drop_all()
    
    # 创建新表
    print("创建新表...")
    db.create_all()
    
    # 添加默认管理员用户
    print("添加默认管理员用户...")
    from werkzeug.security import generate_password_hash
    admin = User.query.filter_by(username='admin').first()
    if not admin:
        admin = User(
            username='admin',
            email='admin@example.com',
            password=generate_password_hash('admin123'),
            role='admin',
            status='active'
        )
        db.session.add(admin)
        db.session.commit()
    
    print("数据库表结构重建完成！")
    print("\n新的表结构:")
    print("- User: id, username, email, password, phone, role, status, created_at")
    print("- Book: id, title, author, isbn, publisher, category, stock, status, book_image_url, small_image_url, average_rating, ratings_count")
    print("- BorrowRecord: id, user_id, book_id, borrow_date, due_date, return_date, status")