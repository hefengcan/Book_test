import sys
import os

# 添加backend目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app import create_app
from app.models import Book, db

app = create_app()

# 中文图书数据（简化版本）
chinese_books = [
    {"title": "今日简史", "author": "尤瓦尔·赫拉利", "publisher": "复旦大学出版社", "isbn": "978-6586-1568", "category": "社会科学", "stock": 15},
    {"title": "呐喊", "author": "鲁迅", "publisher": "中国人民大学出版社", "isbn": "978-3857-3751", "category": "文学", "stock": 18},
    {"title": "教育统计学", "author": "王孝玲", "publisher": "复旦大学出版社", "isbn": "978-3125-3303", "category": "教育", "stock": 1},
    {"title": "教育学", "author": "王道俊", "publisher": "北京大学出版社", "isbn": "978-3558-8401", "category": "教育", "stock": 17},
    {"title": "世界通史", "author": "斯塔夫里阿诺斯", "publisher": "复旦大学出版社", "isbn": "978-4027-1702", "category": "历史", "stock": 4},
    {"title": "人类简史", "author": "尤瓦尔·赫拉利", "publisher": "中华书局", "isbn": "978-2355-2415", "category": "社会科学", "stock": 10},
    {"title": "乡村教师", "author": "刘慈欣", "publisher": "北京大学出版社", "isbn": "978-5404-5243", "category": "科幻", "stock": 8},
    {"title": "史记", "author": "司马迁", "publisher": "人民文学出版社", "isbn": "978-8911-6826", "category": "历史", "stock": 5},
    {"title": "围城", "author": "钱钟书", "publisher": "人民文学出版社", "isbn": "978-4696-5569", "category": "文学", "stock": 1},
    {"title": "百年孤独", "author": "加西亚·马尔克斯", "publisher": "商务印书馆", "isbn": "978-6042-4449", "category": "文学", "stock": 13},
    {"title": "未来简史", "author": "尤瓦尔·赫拉利", "publisher": "人民文学出版社", "isbn": "978-2803-2109", "category": "社会科学", "stock": 18},
    {"title": "时间简史", "author": "史蒂芬·霍金", "publisher": "商务印书馆", "isbn": "978-4919-9251", "category": "社会科学", "stock": 10},
    {"title": "三体", "author": "刘慈欣", "publisher": "上海人民出版社", "isbn": "978-1533-3725", "category": "科幻", "stock": 16},
    {"title": "平凡的世界", "author": "路遥", "publisher": "中华书局", "isbn": "978-9421-7841", "category": "文学", "stock": 11},
    {"title": "红楼梦", "author": "曹雪芹", "publisher": "商务印书馆", "isbn": "978-9010-1906", "category": "文学", "stock": 10},
    {"title": "水浒传", "author": "施耐庵", "publisher": "中华书局", "isbn": "978-9789-5300", "category": "文学", "stock": 14},
    {"title": "西游记", "author": "吴承恩", "publisher": "北京大学出版社", "isbn": "978-1198-2011", "category": "文学", "stock": 6},
    {"title": "小王子", "author": "安托万·德·圣-埃克苏佩里", "publisher": "北京大学出版社", "isbn": "978-2766-9582", "category": "儿童读物", "stock": 5},
    {"title": "流浪地球", "author": "刘慈欣", "publisher": "上海人民出版社", "isbn": "978-4641-9914", "category": "科幻", "stock": 19},
    {"title": "格林童话", "author": "雅各布·格林, 威廉·格林", "publisher": "复旦大学出版社", "isbn": "978-4118-6881", "category": "儿童读物", "stock": 7}
]

# 生成图书封面图片URL的模板
def get_book_image_url(title, author, category):
    # 使用Lorem Picsum作为占位图
    return f"https://picsum.photos/seed/{title.replace(' ', '_')}/300/400"

with app.app_context():
    added_count = 0
    skipped_count = 0
    
    for book_data in chinese_books:
        # 检查图书是否已存在
        existing_book = Book.query.filter_by(isbn=book_data['isbn']).first()
        if existing_book:
            print(f"图书已存在，跳过: {book_data['title']}")
            skipped_count += 1
            continue
        
        # 生成图书封面URL
        book_image_url = get_book_image_url(book_data['title'], book_data['author'], book_data['category'])
        
        # 创建新图书（不指定ID，让数据库自动生成）
        new_book = Book(
            title=book_data['title'],
            author=book_data['author'],
            publisher=book_data['publisher'],
            isbn=book_data['isbn'],
            category=book_data['category'],
            stock=book_data['stock'],
            book_image_url=book_image_url,
            small_image_url=book_image_url,
            status='available',
            average_rating=4.5,
            ratings_count=100
        )
        
        db.session.add(new_book)
        added_count += 1
        print(f"添加图书: {book_data['title']}")
        
        # 每添加5本提交一次
        if added_count % 5 == 0:
            db.session.commit()
    
    # 最后提交剩余的
    db.session.commit()
    print(f"\n完成！添加了 {added_count} 本图书，跳过了 {skipped_count} 本已存在的图书")
