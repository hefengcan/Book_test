import numpy as np
import pandas as pd
from sklearn.metrics.pairwise import cosine_similarity
from library.models import User, Book, Rating, BorrowRecord

class CollaborativeFiltering:
    def __init__(self):
        self.user_item_matrix = None
        self.user_similarity = None
        self.user_ids = None
        self.book_ids = None
    
    def build_user_item_matrix(self):
        """构建用户-物品矩阵"""
        try:
            # 获取所有用户和图书
            users = User.objects.all()
            books = Book.objects.all()
            
            # 获取用户ID和图书ID列表
            self.user_ids = [user.id for user in users]
            self.book_ids = [book.id for book in books]
            
            # 创建用户-物品矩阵
            matrix = np.zeros((len(self.user_ids), len(self.book_ids)))
            
            # 填充评分数据
            ratings = Rating.objects.all()
            for rating in ratings:
                if rating.user.id in self.user_ids and rating.book.id in self.book_ids:
                    user_idx = self.user_ids.index(rating.user.id)
                    book_idx = self.book_ids.index(rating.book.id)
                    matrix[user_idx, book_idx] = rating.score or 0
            
            # 填充借阅记录（作为隐式反馈）
            borrow_records = BorrowRecord.objects.filter(status='returned')
            for record in borrow_records:
                if record.user.id in self.user_ids and record.book.id in self.book_ids:
                    user_idx = self.user_ids.index(record.user.id)
                    book_idx = self.book_ids.index(record.book.id)
                    if matrix[user_idx, book_idx] == 0:
                        matrix[user_idx, book_idx] = 3  # 默认评分
            
            self.user_item_matrix = matrix
            return matrix
        except Exception as e:
            print(f"构建用户-物品矩阵时出错: {e}")
            return None
    
    def calculate_user_similarity(self):
        """计算用户相似度"""
        try:
            if self.user_item_matrix is None:
                self.build_user_item_matrix()
            
            # 使用余弦相似度计算用户相似度
            self.user_similarity = cosine_similarity(self.user_item_matrix)
            return self.user_similarity
        except Exception as e:
            print(f"计算用户相似度时出错: {e}")
            return None
    
    def get_recommendations(self, user_id, top_n=10, k=5):
        """获取用户推荐
        
        Args:
            user_id: 用户ID
            top_n: 推荐数量
            k: 相似用户数量
            
        Returns:
            推荐图书列表
        """
        try:
            if self.user_item_matrix is None:
                self.build_user_item_matrix()
            if self.user_similarity is None:
                self.calculate_user_similarity()
            
            # 检查用户是否在矩阵中
            if user_id not in self.user_ids:
                return []
            
            # 获取用户索引
            user_idx = self.user_ids.index(user_id)
            
            # 获取用户已交互的图书
            user_interacted = set()
            for i, score in enumerate(self.user_item_matrix[user_idx]):
                if score > 0:
                    user_interacted.add(self.book_ids[i])
            
            # 获取最相似的k个用户
            similar_users = np.argsort(self.user_similarity[user_idx])[::-1][1:k+1]
            
            # 计算图书推荐分数
            book_scores = {}
            for similar_user_idx in similar_users:
                similarity = self.user_similarity[user_idx][similar_user_idx]
                for i, score in enumerate(self.user_item_matrix[similar_user_idx]):
                    book_id = self.book_ids[i]
                    if book_id not in user_interacted and score > 0:
                        if book_id not in book_scores:
                            book_scores[book_id] = 0
                        book_scores[book_id] += similarity * score
            
            # 排序并获取top_n推荐
            sorted_books = sorted(book_scores.items(), key=lambda x: x[1], reverse=True)[:top_n]
            recommended_book_ids = [book_id for book_id, _ in sorted_books]
            
            # 获取图书详情
            recommended_books = Book.objects.filter(id__in=recommended_book_ids)
            return list(recommended_books)
        except Exception as e:
            print(f"获取推荐时出错: {e}")
            return []
    
    def update_model(self):
        """更新推荐模型"""
        self.build_user_item_matrix()
        self.calculate_user_similarity()
        print("推荐模型已更新")

if __name__ == "__main__":
    # 初始化Django环境
    import os
    import django
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'smart_library.settings')
    django.setup()
    
    # 测试推荐系统
    cf = CollaborativeFiltering()
    cf.build_user_item_matrix()
    cf.calculate_user_similarity()
    
    # 假设用户ID为1
    recommendations = cf.get_recommendations(1)
    print(f"为用户1推荐的图书: {[book.title for book in recommendations]}")