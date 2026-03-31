import sys
import os
import requests
import json

# 添加当前目录到系统路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# 导入Flask应用和数据库模型
from app import app, db
from app.models import Book

# Goodreads API密钥（需要替换为实际的API密钥）
GOODREADS_API_KEY = 'YOUR_API_KEY'
GOODREADS_API_URL = 'https://www.goodreads.com/book/show/{book_id}?key={api_key}&format=json'

def get_book_details(book_id):
    """通过Goodreads API获取图书详情"""
    try:
        url = GOODREADS_API_URL.format(book_id=book_id, api_key=GOODREADS_API_KEY)
        response = requests.get(url, timeout=10)
        response.raise_for_status()  # 检查HTTP错误
        data = response.json()
        return data.get('book', {})
    except Exception as e:
        print(f"获取图书 {book_id} 详情时出错: {str(e)}")
        return {}

def extract_categories(book_details):
    """从图书详情中提取分类信息"""
    categories = []
    
    # 尝试从shelves中提取分类
    shelves = book_details.get('popular_shelves', {}).get('shelf', [])
    if not isinstance(shelves, list):
        shelves = [shelves]
    
    for shelf in shelves:
        category = shelf.get('@name')
        if category and category not in categories:
            categories.append(category)
    
    # 尝试从categories中提取分类
    if not categories:
        categories_data = book_details.get('categories', {})
        if categories_data:
            category_list = categories_data.get('category', [])
            if not isinstance(category_list, list):
                category_list = [category_list]
            for cat in category_list:
                category = cat.get('@name')
                if category and category not in categories:
                    categories.append(category)
    
    return categories

def update_book_category(book_id, categories):
    """更新图书分类"""
    try:
        book = Book.query.filter_by(goodreads_book_id=book_id).first()
        if book:
            # 使用第一个分类作为主分类
            if categories:
                main_category = categories[0]
                # 映射英文分类到中文
                category_map = {
                    'fiction': '文学',
                    'science fiction': '科幻',
                    'fantasy': '奇幻',
                    'young adult': '青少年',
                    'children': '儿童读物',
                    'non-fiction': '非虚构',
                    'history': '历史',
                    'biography': '传记',
                    'memoir': '回忆录',
                    'self-help': '自助',
                    'business': '商业',
                    'science': '科学',
                    'technology': '技术',
                    'education': '教育',
                    'philosophy': '哲学',
                    'psychology': '心理学',
                    'sociology': '社会学',
                    'politics': '政治',
                    'religion': '宗教',
                    'art': '艺术',
                    'music': '音乐',
                    'travel': '旅行',
                    'cooking': '烹饪',
                    'health': '健康',
                    'sports': '体育'
                }
                # 转换分类
                if main_category.lower() in category_map:
                    book.category = category_map[main_category.lower()]
                else:
                    book.category = main_category
                db.session.commit()
                print(f"更新图书 {book.title} 分类为: {book.category}")
            else:
                print(f"图书 {book.title} 未找到分类信息")
        else:
            print(f"未找到ID为 {book_id} 的图书")
    except Exception as e:
        print(f"更新图书分类时出错: {str(e)}")
        db.session.rollback()

def main():
    """主函数"""
    with app.app_context():
        print("开始更新图书分类...")
        
        # 获取所有图书
        books = Book.query.all()
        total_books = len(books)
        print(f"共有 {total_books} 本图书需要更新分类")
        
        # 遍历图书并更新分类
        for i, book in enumerate(books):
            if book.goodreads_book_id:
                print(f"\n处理第 {i+1}/{total_books} 本图书: {book.title}")
                # 获取图书详情
                book_details = get_book_details(book.goodreads_book_id)
                if book_details:
                    # 提取分类
                    categories = extract_categories(book_details)
                    if categories:
                        print(f"找到分类: {categories}")
                        # 更新分类
                        update_book_category(book.goodreads_book_id, categories)
                    else:
                        print("未找到分类信息")
                else:
                    print("获取图书详情失败")
            else:
                print(f"\n跳过第 {i+1}/{total_books} 本图书: {book.title} (无Goodreads ID)")
        
        print("\n图书分类更新完成！")

if __name__ == '__main__':
    main()
