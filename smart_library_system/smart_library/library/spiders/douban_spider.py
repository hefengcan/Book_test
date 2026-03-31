import requests
from bs4 import BeautifulSoup
import time
import random
import sys
import os

class DoubanSpider:
    def __init__(self, cover_save_dir='../../../covers'):
        # 添加项目根目录到sys.path，确保Python能够找到smart_library模块
        current_dir = os.path.dirname(os.path.abspath(__file__))
        project_root = os.path.abspath(os.path.join(current_dir, '../../..'))
        sys.path.insert(0, project_root)
        print(f"添加项目根目录到sys.path: {project_root}")
        
        # 初始化Django环境
        import django
        os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'smart_library.settings')
        print("设置DJANGO_SETTINGS_MODULE为smart_library.settings")
        django.setup()
        print("Django环境初始化成功")
        
        # 现在可以导入模型
        from library.models import ExternalBookData, Book, BookCategory
        self.ExternalBookData = ExternalBookData
        self.Book = Book
        self.BookCategory = BookCategory
        print("模型导入成功")
        
        self.base_url = "https://book.douban.com"
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
        }
    
    def get_top250_books(self, pages=10):
        """获取豆瓣图书Top250"""
        books = []
        for page in range(0, pages * 25, 25):
            url = f"{self.base_url}/top250?start={page}"
            try:
                response = requests.get(url, headers=self.headers, timeout=10)
                response.raise_for_status()
                soup = BeautifulSoup(response.text, 'lxml')
                
                # 解析图书列表
                book_list = soup.find_all('tr', class_='item')
                for book_item in book_list:
                    book_data = self._parse_book_item(book_item)
                    if book_data:
                        books.append(book_data)
                        # 保存数据到数据库
                        self._save_to_database(book_data)
                
                # 随机延迟，避免被封
                time.sleep(random.uniform(2, 5))
            except Exception as e:
                print(f"爬取豆瓣图书Top250时出错: {e}")
        return books
    
    def get_books_by_category(self, category, count=66):
        """根据分类爬取图书"""
        books = []
        page = 0
        
        while len(books) < count:
            url = f"{self.base_url}/tag/{category}?start={page * 20}"
            print(f"正在请求 URL: {url}")
            try:
                response = requests.get(url, headers=self.headers, timeout=10)
                response.raise_for_status()
                print(f"请求成功，状态码: {response.status_code}")
                soup = BeautifulSoup(response.text, 'lxml')
                
                # 解析图书列表
                book_list = soup.find_all('li', class_='subject-item')
                if not book_list:
                    print(f"未找到图书列表，停止爬取 {category} 分类")
                    break
                
                print(f"找到 {len(book_list)} 本图书")
                
                for book_item in book_list:
                    if len(books) >= count:
                        break
                    
                    book_data = self._parse_tag_book_item(book_item, category)
                    if book_data:
                        books.append(book_data)
                        # 保存数据到数据库
                        self._save_to_database(book_data)
                        print(f"已保存图书: {book_data['title']}")
                    else:
                        print("解析图书失败")
                
                # 随机延迟，避免被封
                delay = random.uniform(2, 5)
                print(f"等待 {delay:.2f} 秒后继续")
                time.sleep(delay)
                page += 1
            except Exception as e:
                print(f"爬取豆瓣图书分类 {category} 时出错: {e}")
                import traceback
                traceback.print_exc()
                break
        
        print(f"成功爬取 {category} 分类图书 {len(books)} 本")
        return books
    
    def _parse_tag_book_item(self, book_item, category):
        """解析标签页面的单个图书项"""
        try:
            # 获取封面信息
            info_div = book_item.find('div', class_='info')
            if not info_div:
                return None
            
            # 获取封面图片URL
            cover_div = book_item.find('div', class_='pic')
            cover_url = ''
            if cover_div:
                img_tag = cover_div.find('img')
                if img_tag and 'src' in img_tag.attrs:
                    cover_url = img_tag['src']
            
            # 获取书名
            title_div = info_div.find('h2')
            if not title_div:
                return None
            
            title = title_div.get_text(strip=True).replace('\n', '').replace('  ', ' ')
            if ' ' in title:
                title = title.split()[0]
            
            # 获取链接
            detail_url = title_div.find('a')['href']
            
            # 获取作者、出版社、出版日期、价格
            info_line = info_div.find('div', class_='pub').get_text(strip=True)
            info_parts = info_line.split(' / ')
            author = info_parts[0] if len(info_parts) > 0 else ''
            publisher = info_parts[1] if len(info_parts) > 1 else ''
            publish_date = info_parts[2] if len(info_parts) > 2 else ''
            price = info_parts[3] if len(info_parts) > 3 else ''
            
            # 获取评分
            rating_div = info_div.find('div', class_='star clearfix')
            rating = rating_div.find('span', class_='rating_nums').get_text(strip=True) if rating_div else '0'
            
            # 获取评论数量
            review_count = rating_div.find('span', class_='pl').get_text(strip=True).replace('(', '').replace(')', '') if rating_div else '0'
            
            # 获取标签
            tags = [category]
            
            # 获取借阅人数（读过、想读、在读）
            read_count, want_read_count, reading_count = self._get_reading_stats(detail_url)
            
            return {
                'title': title,
                'author': author,
                'detail_url': detail_url,
                'publisher': publisher,
                'publish_date': publish_date,
                'price': price,
                'rating': rating,
                'review_count': review_count,
                'read_count': read_count,
                'want_read_count': want_read_count,
                'reading_count': reading_count,
                'tags': ','.join(tags),
                'source': 'douban',
                'cover_url': cover_url
            }
        except Exception as e:
            print(f"解析标签页面图书项时出错: {e}")
            return None
    
    def _get_reading_stats(self, detail_url):
        """从图书详情页面获取阅读统计数据"""
        read_count = 0
        want_read_count = 0
        reading_count = 0
        
        try:
            # 发送请求获取详情页面
            response = requests.get(detail_url, headers=self.headers, timeout=10)
            response.raise_for_status()
            soup = BeautifulSoup(response.text, 'lxml')
            
            # 查找阅读统计区域
            div_summary = soup.find('div', id='interest_sectl')
            if not div_summary:
                return read_count, want_read_count, reading_count
            
            # 查找阅读统计数据
            stats = div_summary.find_all('div', class_='rating_sum')
            if not stats:
                # 尝试另一种结构
                stats = div_summary.find_all('div', class_='rating_betterthan')
                if not stats:
                    return read_count, want_read_count, reading_count
            
            # 查找具体的阅读数据
            for stat in stats:
                text = stat.get_text(strip=True)
                if '读过' in text:
                    # 提取读过人数
                    import re
                    match = re.search(r'读过\((\d+)\)', text)
                    if match:
                        read_count = int(match.group(1))
                elif '想读' in text:
                    # 提取想读人数
                    import re
                    match = re.search(r'想读\((\d+)\)', text)
                    if match:
                        want_read_count = int(match.group(1))
                elif '在读' in text:
                    # 提取在读人数
                    import re
                    match = re.search(r'在读\((\d+)\)', text)
                    if match:
                        reading_count = int(match.group(1))
            
            # 如果上面的方法没找到，尝试另一种结构
            if read_count == 0 and want_read_count == 0 and reading_count == 0:
                interest_items = div_summary.find_all('span', class_='pl')
                for item in interest_items:
                    text = item.get_text(strip=True)
                    if '读过' in text:
                        # 提取读过人数
                        import re
                        match = re.search(r'读过\s*(\d+)', text)
                        if match:
                            read_count = int(match.group(1))
                    elif '想读' in text:
                        # 提取想读人数
                        import re
                        match = re.search(r'想读\s*(\d+)', text)
                        if match:
                            want_read_count = int(match.group(1))
                    elif '在读' in text:
                        # 提取在读人数
                        import re
                        match = re.search(r'在读\s*(\d+)', text)
                        if match:
                            reading_count = int(match.group(1))
            
        except Exception as e:
            print(f"获取阅读统计数据时出错: {e}")
        
        return read_count, want_read_count, reading_count
    
    def _parse_book_item(self, book_item):
        """解析单个图书项"""
        try:
            # 获取封面信息
            cover_div = book_item.find('div', class_='pl2')
            if not cover_div:
                return None
            
            # 获取封面图片URL
            img_div = book_item.find('a', class_='nbg')
            cover_url = ''
            if img_div:
                img_tag = img_div.find('img')
                if img_tag and 'src' in img_tag.attrs:
                    cover_url = img_tag['src']
            
            # 获取书名
            title = cover_div.find('a').get_text(strip=True).replace('\n', '').replace('  ', ' ')
            if ' ' in title:
                title = title.split()[0]
            
            # 获取链接
            detail_url = cover_div.find('a')['href']
            
            # 获取作者、出版社、出版日期、价格
            info_line = book_item.find('p', class_='pl').get_text(strip=True)
            info_parts = info_line.split(' / ')
            author = info_parts[0] if len(info_parts) > 0 else ''
            publisher = info_parts[1] if len(info_parts) > 1 else ''
            publish_date = info_parts[2] if len(info_parts) > 2 else ''
            price = info_parts[3] if len(info_parts) > 3 else ''
            
            # 获取评分
            rating_div = book_item.find('div', class_='star clearfix')
            rating = rating_div.find('span', class_='rating_nums').get_text(strip=True) if rating_div else '0'
            
            # 获取评论数量
            review_count = rating_div.find('span', class_='pl').get_text(strip=True).replace('(', '').replace(')', '') if rating_div else '0'
            
            # 获取标签
            tags = []
            tag_divs = book_item.find_all('span', class_='tags')
            if tag_divs:
                for tag_div in tag_divs:
                    tag_links = tag_div.find_all('a')
                    for tag_link in tag_links:
                        tags.append(tag_link.get_text(strip=True))
            
            # 获取借阅人数（读过、想读、在读）
            read_count, want_read_count, reading_count = self._get_reading_stats(detail_url)
            
            return {
                'title': title,
                'author': author,
                'detail_url': detail_url,
                'publisher': publisher,
                'publish_date': publish_date,
                'price': price,
                'rating': rating,
                'review_count': review_count,
                'read_count': read_count,
                'want_read_count': want_read_count,
                'reading_count': reading_count,
                'tags': ','.join(tags),
                'source': 'douban',
                'cover_url': cover_url
            }
        except Exception as e:
            print(f"解析图书项时出错: {e}")
            return None
    
    def _save_to_database(self, book_data):
        """保存图书数据到数据库"""
        try:
            # 从URL中提取外部ID
            external_id = book_data['detail_url'].split('/')[-2]
            
            # 处理评分
            try:
                rating = float(book_data['rating']) if book_data['rating'] and book_data['rating'] != '0' else None
            except:
                rating = None
            
            # 处理评论数量
            try:
                review_count_str = book_data['review_count']
                if '人评价' in review_count_str:
                    review_count = int(review_count_str.replace('人评价', '').strip())
                else:
                    review_count = int(review_count_str.strip()) if review_count_str.strip().isdigit() else 0
            except:
                review_count = 0
            
            # 处理阅读统计数据
            read_count = book_data.get('read_count', 0)
            want_read_count = book_data.get('want_read_count', 0)
            reading_count = book_data.get('reading_count', 0)
            
            # 处理封面URL
            cover_url = book_data.get('cover_url', '')
            
            # 检查是否已存在
            existing = self.ExternalBookData.objects.filter(source='douban', external_id=external_id).first()
            if existing:
                # 更新现有数据
                existing.title = book_data['title']
                existing.author = book_data['author']
                existing.external_rating = rating
                existing.review_count = review_count
                existing.read_count = read_count
                existing.want_read_count = want_read_count
                existing.reading_count = reading_count
                existing.tags = book_data['tags']
                existing.publisher = book_data['publisher']
                existing.publish_date = book_data['publish_date']
                existing.price = book_data['price']
                existing.detail_url = book_data['detail_url']
                # 检查模型是否有cover_url字段
                if hasattr(existing, 'cover_url'):
                    existing.cover_url = cover_url
                existing.save()
            else:
                # 准备创建数据的字段
                create_data = {
                    'source': 'douban',
                    'external_id': external_id,
                    'title': book_data['title'],
                    'author': book_data['author'],
                    'external_rating': rating,
                    'review_count': review_count,
                    'read_count': read_count,
                    'want_read_count': want_read_count,
                    'reading_count': reading_count,
                    'tags': book_data['tags'],
                    'publisher': book_data['publisher'],
                    'publish_date': book_data['publish_date'],
                    'price': book_data['price'],
                    'detail_url': book_data['detail_url']
                }
                # 检查模型是否有cover_url字段
                if hasattr(self.ExternalBookData, 'cover_url'):
                    create_data['cover_url'] = cover_url
                # 创建新数据
                self.ExternalBookData.objects.create(**create_data)
        except Exception as e:
            print(f"保存豆瓣图书数据到数据库时出错: {e}")

if __name__ == "__main__":
    # 运行爬虫
    spider = DoubanSpider()
    spider.get_top250_books(pages=1)