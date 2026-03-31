import sys
import os
import pandas as pd
import json
from datetime import datetime

# 添加当前目录到系统路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# 导入Flask应用和数据库模型
from app import app, db
from app.models import Book

# 数据文件路径
DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data', 'goodbooks-10k')
BOOKS_CSV = os.path.join(DATA_DIR, 'books.csv')

# 分类映射函数
def get_book_category(title, language_code):
    # 语言映射
    language_map = {
        'eng': '英语',
        'en-US': '英语',
        'en-CA': '英语',
        'en-GB': '英语',
        'fre': '法语',
        'spa': '西班牙语',
        'ger': '德语',
        'ita': '意大利语',
        'por': '葡萄牙语',
        'jpn': '日语',
        'chi': '中文',
        'rus': '俄语'
    }
    
    # 基于书名的分类
    title_lower = title.lower()
    
    # 特殊系列图书分类
    special_series = {
        'harry potter': '儿童读物',
        'hunger games': '青少年',
        'twilight': '青少年',
        'percy jackson': '儿童读物',
        'diary of a wimpy kid': '儿童读物',
        'divergent': '青少年',
        'maze runner': '青少年',
        'the fault in our stars': '青少年',
        'th Hunger Games': '青少年'
    }
    
    # 检查特殊系列
    for series, category in special_series.items():
        if series in title_lower:
            return category
    
    # 科幻类
    sci_fi_keywords = ['science fiction', 'sci-fi', '科幻', 'future', 'space', 'star', 'galaxy', 'alien', 'robot', 'dystopian']
    for keyword in sci_fi_keywords:
        if keyword in title_lower:
            return '科幻'
    
    # 奇幻类
    fantasy_keywords = ['fantasy', '奇幻', 'magic', 'wizard', 'witch', 'dragon', 'kingdom', 'myth', 'harry potter']
    for keyword in fantasy_keywords:
        if keyword in title_lower:
            return '奇幻'
    
    # 儿童读物
    children_keywords = ['children', 'child', 'kids', 'juvenile', '童话', '儿童', 'harry potter', 'wizard', 'magic']
    for keyword in children_keywords:
        if keyword in title_lower:
            return '儿童读物'
    
    # 文学类
    literature_keywords = ['novel', 'fiction', 'literature', '小说', '文学']
    for keyword in literature_keywords:
        if keyword in title_lower:
            return '文学'
    
    # 历史类
    history_keywords = ['history', 'historical', '历史', 'biography', 'memoir']
    for keyword in history_keywords:
        if keyword in title_lower:
            return '历史'
    
    # 教育类
    education_keywords = ['education', 'textbook', 'learning', '教育', '教材']
    for keyword in education_keywords:
        if keyword in title_lower:
            return '教育'
    
    # 社会科学
    social_science_keywords = ['sociology', 'psychology', 'philosophy', 'politics', '社会', '心理', '哲学']
    for keyword in social_science_keywords:
        if keyword in title_lower:
            return '社会科学'
    
    # 青少年类
    young_adult_keywords = ['young adult', 'ya', '青少年']
    for keyword in young_adult_keywords:
        if keyword in title_lower:
            return '青少年'
    
    # 默认使用语言分类
    return language_map.get(language_code, '其他')

# 处理数据导入
def import_books():
    print("开始导入Goodbooks-10K数据集...")
    
    try:
        # 读取books.csv文件
        df = pd.read_csv(BOOKS_CSV)
        print(f"成功读取文件，共{len(df)}条记录")
        
        # 导入图书数据
        imported_count = 0
        skipped_count = 0
        
        for index, row in df.iterrows():
            try:
                # 检查ISBN是否为NULL或NaN
                isbn = row.get('isbn')
                if pd.isna(isbn):
                    skipped_count += 1
                    continue
                
                # 检查ISBN是否已存在
                existing_book = Book.query.filter_by(isbn=isbn).first()
                if existing_book:
                    skipped_count += 1
                    continue
                
                # 获取分类
                category = get_book_category(row['title'], row.get('language_code', 'Unknown'))
                
                # 创建图书记录
                book = Book(
                    title=row['title'],
                    author=row['authors'],
                    isbn=isbn,
                    publisher=row.get('publisher', ''),
                    category=category,
                    stock=5,  # 默认库存5本
                    status='available',
                    book_image_url=row.get('image_url', ''),
                    small_image_url=row.get('small_image_url', ''),
                    average_rating=row.get('average_rating', 0.0),
                    ratings_count=row.get('ratings_count', 0)
                )
                
                # 处理出版日期（如果有）
                if 'original_publication_year' in row and pd.notna(row['original_publication_year']):
                    try:
                        year = int(row['original_publication_year'])
                        book.publish_date = datetime(year, 1, 1).date()
                    except:
                        pass
                
                db.session.add(book)
                imported_count += 1
                
                # 每1000本书提交一次
                if imported_count % 1000 == 0:
                    db.session.commit()
                    print(f"已导入 {imported_count} 本书...")
                    
            except Exception as e:
                print(f"导入第{index+1}本书时出错: {str(e)}")
                skipped_count += 1
                continue
        
        # 提交剩余的记录
        db.session.commit()
        
        print(f"图书导入完成！")
        print(f"成功导入: {imported_count} 本")
        print(f"跳过: {skipped_count} 本")
        
    except Exception as e:
        print(f"导入过程中发生错误: {str(e)}")
        db.session.rollback()

# 生成初始分析结果
def generate_initial_analysis():
    print("\n开始生成初始分析结果...")
    
    try:
        # 获取所有图书
        books = Book.query.all()
        total_books = len(books)
        
        # 计算核心指标
        total_ratings = sum(book.ratings_count for book in books if book.ratings_count)
        avg_rating = sum(book.average_rating for book in books if book.average_rating) / total_books if total_books > 0 else 0
        popular_books = sum(1 for book in books if book.average_rating >= 4.0)
        
        print(f"核心指标:")
        print(f"- 总图书数: {total_books}")
        print(f"- 总评分数: {total_ratings}")
        print(f"- 平均评分: {avg_rating:.2f}")
        print(f"- 高分图书数: {popular_books}")
        
        # 生成热门图书排行榜
        top_books = sorted(books, key=lambda x: x.average_rating if x.average_rating else 0, reverse=True)[:10]
        print("\n热门图书 Top 10:")
        for i, book in enumerate(top_books, 1):
            print(f"{i}. {book.title} - {book.author} (评分: {book.average_rating})")
        
        # 生成分类分布
        category_dist = {}
        for book in books:
            category = book.category or 'Unknown'
            category_dist[category] = category_dist.get(category, 0) + 1
        
        print("\n分类分布:")
        for category, count in category_dist.items():
            print(f"- {category}: {count} 本")
        
        print("分析结果生成完成！")
        
    except Exception as e:
        print(f"生成分析结果时出错: {str(e)}")

# 设置系统默认配置
def set_default_configs():
    print("\n设置系统默认配置...")
    print("系统配置功能已移除，使用硬编码默认值")
    print("系统默认配置设置完成！")

# 主函数
if __name__ == '__main__':
    with app.app_context():
        # 初始化数据库表
        db.create_all()
        print("数据库表初始化完成")
        
        # 导入图书数据
        import_books()
        
        # 生成初始分析结果
        generate_initial_analysis()
        
        # 设置系统默认配置
        set_default_configs()
        
        print("\nGoodbooks-10K数据集导入和初始化完成！")
