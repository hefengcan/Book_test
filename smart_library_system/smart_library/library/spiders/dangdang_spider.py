import requests
from bs4 import BeautifulSoup
import time
import random
import sys
import os

# 只在直接运行时初始化Django环境
if __name__ == "__main__":
    # 初始化Django环境
    import django
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'smart_library.settings')
    django.setup()

# 导入模型
try:
    from library.models import ExternalBookData, Book, BookCategory
except ImportError:
    # 如果在模块导入时失败，将在运行时处理
    pass

class DangDangSpider:
    def __init__(self, cover_save_dir='../../../covers'):
        # 确保Django环境已初始化
        try:
            import django
            if not django.conf.settings.configured:
                os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'smart_library.settings')
                django.setup()
        except ImportError:
            pass
        
        # 确保模型已导入
        global ExternalBookData, Book, BookCategory
        try:
            from library.models import ExternalBookData, Book, BookCategory
        except ImportError:
            # 添加项目根目录到sys.path
            sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../..')))
            from library.models import ExternalBookData, Book, BookCategory
        
        self.base_url = "http://category.dangdang.com"
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
        }
    
    def get_bestsellers(self, category_id="01.00.00.00.00.00", pages=5):
        """获取当当网畅销书"""
        books = []
        for page in range(1, pages + 1):
            url = f"{self.base_url}/{category_id}.html?paging={page}"
            try:
                response = requests.get(url, headers=self.headers, timeout=10)
                response.raise_for_status()
                soup = BeautifulSoup(response.text, 'lxml')
                
                # 解析图书列表
                book_list = soup.find_all('li', class_='line1')
                for book_item in book_list:
                    book_data = self._parse_book_item(book_item)
                    if book_data:
                        books.append(book_data)
                        # 保存数据到数据库
                        self._save_to_database(book_data)
                
                # 随机延迟，避免被封
                time.sleep(random.uniform(2, 5))
            except Exception as e:
                print(f"爬取当当网畅销书时出错: {e}")
        return books
    
    def _parse_book_item(self, book_item):
        """解析单个图书项"""
        try:
            # 获取封面信息
            cover_div = book_item.find('a', class_='pic')
            if not cover_div:
                return None
            
            # 获取封面图片URL
            cover_url = ''
            if cover_div:
                img_tag = cover_div.find('img')
                if img_tag:
                    if 'src' in img_tag.attrs:
                        cover_url = img_tag['src']
                    elif 'data-original' in img_tag.attrs:
                        cover_url = img_tag['data-original']
            
            # 获取书名
            title = book_item.find('a', class_='name').get_text(strip=True)
            
            # 获取链接
            detail_url = cover_div['href']
            
            # 获取作者
            author = book_item.find('a', class_='info').get_text(strip=True) if book_item.find('a', class_='info') else ''
            
            # 获取出版社
            publisher = book_item.find('a', class_='shop').get_text(strip=True) if book_item.find('a', class_='shop') else ''
            
            # 获取价格
            price = book_item.find('span', class_='price_n').get_text(strip=True) if book_item.find('span', class_='price_n') else ''
            
            # 获取评分
            rating = '0'  # 当当网可能没有直接的评分
            
            # 获取评论数量
            review_count = '0'
            
            # 获取标签
            tags = []
            
            return {
                'title': title,
                'author': author,
                'detail_url': detail_url,
                'publisher': publisher,
                'price': price,
                'rating': rating,
                'review_count': review_count,
                'tags': ','.join(tags),
                'source': 'dangdang',
                'cover_url': cover_url
            }
        except Exception as e:
            print(f"解析图书项时出错: {e}")
            return None
    
    def _save_to_database(self, book_data):
        """保存图书数据到数据库"""
        try:
            # 从URL中提取外部ID
            # 当当网URL格式可能不同，这里使用URL的哈希值作为外部ID
            external_id = str(hash(book_data['detail_url']))
            
            # 处理封面URL
            cover_url = book_data.get('cover_url', '')
            
            # 检查是否已存在
            existing = ExternalBookData.objects.filter(source='dangdang', external_id=external_id).first()
            if existing:
                # 更新现有数据
                existing.title = book_data['title']
                existing.author = book_data['author']
                existing.external_rating = book_data['rating']
                existing.review_count = int(book_data['review_count']) if book_data['review_count'].isdigit() else 0
                existing.tags = book_data['tags']
                existing.publisher = book_data['publisher']
                existing.price = book_data['price']
                existing.detail_url = book_data['detail_url']
                # 检查模型是否有cover_url字段
                if hasattr(existing, 'cover_url'):
                    existing.cover_url = cover_url
                existing.save()
            else:
                # 准备创建数据的字段
                create_data = {
                    'source': 'dangdang',
                    'external_id': external_id,
                    'title': book_data['title'],
                    'author': book_data['author'],
                    'external_rating': book_data['rating'],
                    'review_count': int(book_data['review_count']) if book_data['review_count'].isdigit() else 0,
                    'tags': book_data['tags'],
                    'publisher': book_data['publisher'],
                    'price': book_data['price'],
                    'detail_url': book_data['detail_url']
                }
                # 检查模型是否有cover_url字段
                if hasattr(ExternalBookData, 'cover_url'):
                    create_data['cover_url'] = cover_url
                # 创建新数据
                ExternalBookData.objects.create(**create_data)
        except Exception as e:
            print(f"保存当当网图书数据到数据库时出错: {e}")

if __name__ == "__main__":
    # 初始化Django环境
    import os
    import django
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'smart_library.settings')
    django.setup()
    
    # 运行爬虫
    spider = DangDangSpider()
    spider.get_bestsellers(pages=2)