import sys
import os

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app import app, db
from app.models import Book

with app.app_context():
    # 添加一本测试图书
    existing = Book.query.filter_by(isbn="978-6586-1568").first()
    if not existing:
        new_book = Book(
            title="今日简史",
            author="尤瓦尔·赫拉利",
            publisher="复旦大学出版社",
            isbn="978-6586-1568",
            category="社会科学",
            stock=15,
            book_image_url="https://picsum.photos/seed/book1/300/400",
            small_image_url="https://picsum.photos/seed/book1/300/400",
            status='available',
            average_rating=4.5,
            ratings_count=100
        )
        db.session.add(new_book)
        db.session.commit()
        print("添加了一本图书！")
    else:
        print("图书已存在")
    
    # 显示所有图书
    books = Book.query.all()
    print(f"\n数据库中共有 {len(books)} 本图书")
