#!/usr/bin/env python3
"""
同步ExternalBookData到Book表的脚本
"""

import os
import django
import random

# 初始化Django环境
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'smart_library.settings')
django.setup()

from library.models import ExternalBookData, Book, BookCategory

def get_category_from_tags(tags_str):
    """根据标签获取图书分类"""
    # 定义标签到分类的映射
    tag_category_map = {
        '文学': ['文学', '小说', '散文', '诗歌', '戏剧', '随笔', '杂文'],
        '科幻': ['科幻', '科幻小说', '奇幻', '奇幻小说', '科幻文学', '硬科幻', '软科幻'],
        '历史': ['历史', '历史小说', '历史文化', '历史人物', '历史事件', '历史研究'],
        '科技': ['科技', '科学', '技术', '科普', '科学普及', '科学技术', '自然科学', '社会科学'],
        '艺术': ['艺术', '美术', '音乐', '绘画', '雕塑', '建筑', '设计', '摄影'],
        '哲学': ['哲学', '伦理学', '逻辑学', '美学', '哲学史', '哲学思想'],
        '经济': ['经济', '经济学', '金融学', '财经', '商业', '管理学', '市场营销'],
        '教育': ['教育', '教育学', '教育理论', '教育实践', '教学方法', '学习方法'],
        '心理': ['心理', '心理学', '心理咨询', '心理治疗', '心理健康', '心理分析'],
        '军事': ['军事', '军事历史', '军事理论', '军事科技', '战争', '武器装备']
    }
    
    # 解析标签
    if not tags_str:
        return None
    
    tags = [tag.strip() for tag in tags_str.split(',') if tag.strip()]
    
    # 查找匹配的分类
    for category_name, category_tags in tag_category_map.items():
        for tag in tags:
            if tag in category_tags:
                # 找到或创建分类
                category, created = BookCategory.objects.get_or_create(name=category_name)
                if created:
                    print(f"创建了新分类: {category_name}")
                return category
    
    # 如果没有找到匹配的分类，返回默认分类
    category, created = BookCategory.objects.get_or_create(name='文学')
    return category

def sync_books():
    """同步图书数据"""
    print("开始同步图书数据...")
    
    # 创建默认分类
    default_category, created = BookCategory.objects.get_or_create(name='文学')
    if created:
        print("创建了默认分类: 文学")
    
    # 获取所有外部图书数据
    external_books = ExternalBookData.objects.all()
    total = external_books.count()
    print(f"找到 {total} 本外部图书数据")
    
    # 同步数据
    synced = 0
    skipped = 0
    failed = 0
    
    for i, ext_book in enumerate(external_books):
        try:
            # 检查是否已存在
            existing_book = Book.objects.filter(title=ext_book.title, author=ext_book.author).first()
            if existing_book:
                # 更新现有图书数据
                # 根据标签获取分类
                category = get_category_from_tags(ext_book.tags)
                if category:
                    existing_book.category = category
                
                # 直接设置出版社
                if ext_book.publisher:
                    existing_book.publisher = ext_book.publisher
                
                # 处理日期
                try:
                    date_str = ext_book.publish_date
                    if date_str:
                        # 检查是否包含年份
                        if any(char.isdigit() for char in date_str):
                            # 简单处理，只取年份部分
                            import re
                            year_match = re.search(r'\d{4}', date_str)
                            if year_match:
                                existing_book.publish_date = f"{year_match.group()}-01-01"
                except Exception:
                    pass
                
                # 处理价格
                try:
                    price = ext_book.price
                    if price:
                        # 移除"元"字并转换为浮点数
                        price = price.replace('元', '').replace('￥', '').replace(',', '').strip()
                        existing_book.price = float(price)
                except Exception:
                    pass
                
                existing_book.cover_image = f'https://img9.doubanio.com/view/subject/l/public/s{ext_book.external_id}.jpg'
                if ext_book.external_rating:
                    existing_book.average_rating = float(ext_book.external_rating)
                # 使用爬取的读过人数作为借阅次数
                if ext_book.read_count:
                    existing_book.borrow_count = ext_book.read_count
                existing_book.save()
                skipped += 1
                continue
            else:
                # 创建新图书
                book = Book()
                book.title = ext_book.title
                book.author = ext_book.author or '未知作者'
                
                # 根据标签获取分类
                category = get_category_from_tags(ext_book.tags)
                book.category = category or default_category
                
                # 直接设置出版社
                book.publisher = ext_book.publisher or '未知出版社'
                
                # 处理日期
                try:
                    date_str = ext_book.publish_date
                    if date_str:
                        # 检查是否包含年份
                        if any(char.isdigit() for char in date_str):
                            # 简单处理，只取年份部分
                            import re
                            year_match = re.search(r'\d{4}', date_str)
                            if year_match:
                                book.publish_date = f"{year_match.group()}-01-01"
                except Exception:
                    book.publish_date = None
                
                # 处理价格
                try:
                    price = ext_book.price
                    if price:
                        # 移除"元"字并转换为浮点数
                        price = price.replace('元', '').replace('￥', '').replace(',', '').strip()
                        book.price = float(price)
                except Exception:
                    book.price = None
                book.cover_image = f'https://img9.doubanio.com/view/subject/l/public/s{ext_book.external_id}.jpg'
                book.average_rating = float(ext_book.external_rating) if ext_book.external_rating else 0
                # 使用爬取的读过人数作为借阅次数
                book.borrow_count = ext_book.read_count if ext_book.read_count else random.randint(0, 100)
                book.isbn = f'{random.randint(1000000000, 9999999999)}'
                book.summary = f'《{ext_book.title}》是{ext_book.author}的作品'
                book.save()
                synced += 1
            
            # 每5本显示一次进度
            if (i + 1) % 5 == 0:
                print(f"进度: {i + 1}/{total} - 成功: {synced}, 跳过: {skipped}, 失败: {failed}")
                
        except Exception as e:
            failed += 1
            print(f"失败: {ext_book.title} - {e}")
    
    # 最终结果
    print("\n同步完成！")
    print(f"总计: {total}")
    print(f"成功: {synced}")
    print(f"跳过: {skipped}")
    print(f"失败: {failed}")
    
    # 检查最终结果
    final_count = Book.objects.count()
    print(f"\nBook表中最终有 {final_count} 本书")
    
    # 打印所有分类
    categories = BookCategory.objects.all()
    print("\n所有分类:")
    for category in categories:
        print(f"- {category.name}")

if __name__ == "__main__":
    sync_books()
