import csv
import random
from datetime import datetime, timedelta
import os
import sys
import time

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 导入应用和数据库
import os
from app import create_app
from app.models import db, User, Book, BorrowRecord

# 创建应用实例，确保使用与start_server.py相同的数据库配置
app = create_app()

# 不需要覆盖数据库URI，因为现在.env文件中已经设置了绝对路径
# 这样所有组件都会连接到同一个数据库文件

# 打印数据库URI
print(f"数据库URI: {app.config['SQLALCHEMY_DATABASE_URI']}")
print(f"应用根目录: {app.root_path}")

# 导入Goodreads抓取器
try:
    scripts_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'scripts')
    print(f"脚本路径: {scripts_path}")
    sys.path.append(scripts_path)
    from goodreads_scraper import GoodreadsScraper
    print("成功导入GoodreadsScraper")
except Exception as e:
    print(f"导入GoodreadsScraper时出错: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

def fetch_goodreads_borrow_data():
    """从Goodreads抓取借阅数据并存储到数据库"""
    print("开始从Goodreads抓取借阅数据...")
    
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
        
        # 为每个用户生成借阅数据
        for user in users:
            print(f"\n为用户 {user.username} 生成借阅数据...")
            
            # 从goodbooks-10k数据集中随机选择图书
            random.shuffle(books_data)
            selected_books = books_data[:20]  # 选择前20本图书
            
            print(f"为用户 {user.username} 选择了 {len(selected_books)} 本图书")
            
            # 为每条阅读记录创建借阅记录
            today = datetime.now()
            
            for book_data in selected_books:
                # 查找或创建图书
                book_title = book_data['title']
                book = Book.query.filter_by(title=book_title).first()
                
                if not book:
                    # 创建新图书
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
                            isbn = f"{book_data['goodreads_book_id']}"
                        
                        # 检查ISBN是否已存在
                        existing_book = Book.query.filter_by(isbn=isbn).first()
                        if existing_book:
                            # 如果ISBN已存在，使用goodreads_id作为ISBN
                            isbn = f"{book_data['goodreads_book_id']}"
                        
                        new_book = Book(
                            title=book_title,
                            author=book_data['authors'],
                            isbn=isbn,
                            publisher=book_data.get('publisher', ''),
                            category='文学',  # 默认为文学类别
                            stock=random.randint(5, 20),
                            goodreads_book_id=int(book_data['goodreads_book_id']),
                            work_id=int(book_data.get('work_id', 0)) if book_data.get('work_id') else None,
                            book_image_url=book_data.get('image_url', ''),
                            small_image_url=book_data.get('small_image_url', ''),
                            isbn13=book_data.get('isbn13', ''),
                            language_code=book_data.get('language_code', ''),
                            average_rating=float(book_data.get('average_rating', 0)) if book_data.get('average_rating') else 0,
                            ratings_count=int(book_data.get('ratings_count', 0)) if book_data.get('ratings_count') else 0,
                            work_ratings_count=int(book_data.get('work_ratings_count', 0)) if book_data.get('work_ratings_count') else 0,
                            work_text_reviews_count=int(book_data.get('work_text_reviews_count', 0)) if book_data.get('work_text_reviews_count') else 0,
                            publish_date=publish_date
                        )
                        db.session.add(new_book)
                        db.session.flush()  # 获取book.id
                        book = new_book
                        print(f"创建新图书: {book_title}")
                    except Exception as e:
                        print(f"创建图书时出错: {e}")
                        continue
                
                # 检查是否已经存在该用户对该图书的借阅记录
                existing_record = BorrowRecord.query.filter_by(
                    user_id=user.id,
                    book_id=book.id
                ).first()
                
                if existing_record:
                    print(f"用户 {user.username} 对图书 {book_title} 的借阅记录已存在，跳过")
                    continue
                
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
                    status=status,
                    fine_amount=max(0, (return_date - due_date).days * 0.5) if return_date and return_date > due_date else 0.0,
                    fine_paid=random.random() > 0.2 if status == 'overdue' else True
                )
                db.session.add(borrow_record)
            
            # 提交用户的借阅记录
            db.session.commit()
            print(f"成功为用户 {user.username} 添加 {len(selected_books)} 条借阅记录")
        
        # 统计生成的记录
        total_borrows = BorrowRecord.query.count()
        total_books = Book.query.count()
        print(f"\n生成完成！")
        print(f"数据库中共有 {total_books} 本图书")
        print(f"数据库中共有 {total_borrows} 条借阅记录")

if __name__ == '__main__':
    fetch_goodreads_borrow_data()
