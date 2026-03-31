import csv
import random
from datetime import datetime, timedelta
import os
import sys

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 导入应用和数据库
from app import app
from app.models import db, User, Book, BorrowRecord

def generate_borrow_records():
    """生成借阅记录"""
    print("开始生成借阅记录...")
    
    # 读取goodbooks-10k数据集
    books_csv_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data', 'goodbooks-10k', 'books.csv')
    
    if not os.path.exists(books_csv_path):
        print(f"错误：找不到文件 {books_csv_path}")
        return
    
    # 读取图书数据
    books_data = []
    with open(books_csv_path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            books_data.append(row)
    
    print(f"成功读取 {len(books_data)} 本图书")
    
    # 获取用户列表
    with app.app_context():
        users = User.query.all()
        if not users:
            print("错误：数据库中没有用户")
            return
        
        print(f"找到 {len(users)} 个用户")
        
        # 获取现有图书
        existing_books = Book.query.all()
        existing_book_ids = {book.id for book in existing_books}
        existing_isbns = {book.isbn for book in existing_books if book.isbn}
        
        print(f"数据库中已有 {len(existing_books)} 本图书")
        
        # 批量添加图书（如果不存在）
        books_to_add = []
        for book_data in books_data[:1000]:  # 只处理前1000本书
            isbn = book_data.get('isbn', '')
            if isbn and isbn not in existing_isbns:
                try:
                    # 解析出版日期
                    publish_year = book_data.get('original_publication_year', '')
                    publish_date = None
                    if publish_year and publish_year != '':
                        try:
                            year = int(float(publish_year))
                            publish_date = datetime(year, 1, 1).date()
                        except:
                            pass
                    
                    # 处理ISBN重复的情况
                    isbn = book_data.get('isbn', '')
                    if not isbn:
                        isbn = f"{goodreads_id}"
                    
                    # 检查ISBN是否已存在
                    existing_book = Book.query.filter_by(isbn=isbn).first()
                    if existing_book:
                        # 如果ISBN已存在，使用goodreads_id作为ISBN
                        isbn = f"{goodreads_id}"
                    
                    new_book = Book(
                        title=book_data['title'],
                        author=book_data['authors'],
                        isbn=isbn,
                        publisher=book_data.get('publisher', ''),
                        category='文学',  # 默认为文学类别
                        stock=random.randint(5, 20),
                        status='available',
                        book_image_url=book_data.get('image_url', ''),
                        small_image_url=book_data.get('small_image_url', ''),
                        average_rating=float(book_data.get('average_rating', 0)) if book_data.get('average_rating') else 0,
                        ratings_count=int(book_data.get('ratings_count', 0)) if book_data.get('ratings_count') else 0
                    )
                    books_to_add.append(new_book)
                except Exception as e:
                    print(f"添加图书时出错: {e}")
        
        if books_to_add:
            print(f"批量添加 {len(books_to_add)} 本图书...")
            db.session.add_all(books_to_add)
            db.session.commit()
            print("图书添加成功")
        
        # 重新获取所有图书
        all_books = Book.query.all()
        print(f"现在数据库中有 {len(all_books)} 本图书")
        
        # 生成借阅记录
        borrow_records_to_add = []
        today = datetime.now()
        
        for user in users:
            # 为每个用户生成15-20条借阅记录
            borrow_count = random.randint(15, 20)
            
            for _ in range(borrow_count):
                # 随机选择一本书
                book = random.choice(all_books)
                
                # 随机生成借阅日期（过去3个月内）
                borrow_days_ago = random.randint(1, 90)
                borrow_date = today - timedelta(days=borrow_days_ago)
                
                # 生成应还日期（借阅后30天）
                due_date = borrow_date + timedelta(days=30)
                
                # 决定是否已归还
                is_returned = random.random() > 0.3  # 70%的概率已归还
                return_date = None
                status = 'borrowed'
                
                if is_returned:
                    # 生成归还日期（在应还日期前后）
                    return_days_offset = random.randint(-5, 10)  # 可能提前5天或逾期10天
                    return_date = due_date + timedelta(days=return_days_offset)
                    
                    if return_date > due_date:
                        status = 'overdue'
                    else:
                        status = 'returned'
                
                # 创建借阅记录
                borrow_record = BorrowRecord(
                    user_id=user.id,
                    book_id=book.id,
                    borrow_date=borrow_date,
                    due_date=due_date,
                    return_date=return_date,
                    status=status
                )
                borrow_records_to_add.append(borrow_record)
        
        if borrow_records_to_add:
            print(f"批量添加 {len(borrow_records_to_add)} 条借阅记录...")
            db.session.add_all(borrow_records_to_add)
            db.session.commit()
            print("借阅记录添加成功")
        
        # 统计生成的记录
        total_borrows = BorrowRecord.query.count()
        print(f"\n生成完成！")
        print(f"数据库中共有 {len(all_books)} 本图书")
        print(f"数据库中共有 {total_borrows} 条借阅记录")

if __name__ == '__main__':
    generate_borrow_records()