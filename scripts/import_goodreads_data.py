import json
import sys
import os
from datetime import datetime

# 添加backend目录到系统路径
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

from models import db, User, Book, Discussion, Note, Comment
from app import app

def import_goodreads_data(json_file, user_id=1):
    """导入Goodreads数据到系统数据库"""
    try:
        # 读取JSON文件
        with open(json_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        print("=== 开始导入Goodreads数据 ===")
        
        # 连接数据库
        with app.app_context():
            # 导入评论和笔记
            if 'reviews' in data and data['reviews']:
                print("\n=== 导入评论和笔记 ===")
                for i, review in enumerate(data['reviews']):
                    print(f"处理评论 {i+1}/{len(data['reviews'])}")
                    
                    # 查找或创建图书
                    book_title = review['book_title']
                    book = Book.query.filter_by(title=book_title).first()
                    
                    if not book:
                        # 创建新图书
                        book = Book(
                            title=book_title,
                            author="Unknown",  # 从Goodreads数据中提取作者信息
                            isbn=f"GR{i+1}",  # 临时ISBN
                            publisher="Unknown",
                            category="文学",
                            average_rating=review['rating'],
                            status="available"
                        )
                        db.session.add(book)
                        db.session.flush()  # 获取book.id
                    
                    # 创建评论
                    comment = Comment(
                        book_id=book.id,
                        user_id=user_id,
                        content=review['content'],
                        rating=review['rating'],
                        created_at=datetime.now()
                    )
                    db.session.add(comment)
                    
                    # 创建笔记（如果评论内容较长）
                    if len(review['content']) > 100:
                        note = Note(
                            book_id=book.id,
                            user_id=user_id,
                            title=f"关于《{book_title}》的笔记",
                            content=review['content'],
                            is_public=True,
                            created_at=datetime.now()
                        )
                        db.session.add(note)
            
            # 导入小组讨论
            if 'groups' in data and data['groups']:
                print("\n=== 导入小组讨论 ===")
                for group in data['groups']:
                    print(f"处理小组: {group['name']}")
                    
                    # 导入小组讨论
                    if 'discussions' in group and group['discussions']:
                        for i, discussion in enumerate(group['discussions']):
                            print(f"  处理讨论 {i+1}/{len(group['discussions'])}")
                            
                            # 创建讨论
                            new_discussion = Discussion(
                                title=discussion['title'],
                                content=f"来自Goodreads小组: {group['name']}\n\n原始讨论: {discussion['url']}",
                                category="其他",
                                user_id=user_id,
                                replies=0,
                                views=0,
                                created_at=datetime.now(),
                                last_reply_at=datetime.now()
                            )
                            db.session.add(new_discussion)
            
            # 提交所有更改
            db.session.commit()
            print("\n=== 数据导入成功 ===")
            return True
            
    except Exception as e:
        print(f"导入数据时出错: {e}")
        db.session.rollback()
        return False

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="导入Goodreads数据到系统")
    parser.add_argument("json_file", help="Goodreads数据JSON文件路径")
    parser.add_argument("--user_id", type=int, default=1, help="用户ID，默认为1")
    
    args = parser.parse_args()
    
    if os.path.exists(args.json_file):
        import_goodreads_data(args.json_file, args.user_id)
    else:
        print(f"文件不存在: {args.json_file}")
