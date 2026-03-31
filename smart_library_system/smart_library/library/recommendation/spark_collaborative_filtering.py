from pyspark.sql import SparkSession
from pyspark.sql.functions import col, lit, when
from pyspark.ml.recommendation import ALS
from pyspark.ml.evaluation import RegressionEvaluator
from pyspark.ml.feature import StringIndexer
from library.models import User, Book, Rating, BorrowRecord

class SparkCollaborativeFiltering:
    def __init__(self):
        # 初始化Spark会话
        self.spark = SparkSession.builder \
            .appName("BookRecommendationSystem") \
            .master("local[*]") \
            .config("spark.executor.memory", "2g") \
            .config("spark.driver.memory", "1g") \
            .getOrCreate()
        
        self.als_model = None
        self.user_indexer = None
        self.book_indexer = None
    
    def get_ratings_dataframe(self):
        """
        获取评分数据的Spark DataFrame
        
        Returns:
            DataFrame: 评分数据
        """
        # 获取所有评分记录
        ratings = Rating.objects.all()
        
        # 转换为Spark DataFrame
        rating_data = []
        for rating in ratings:
            rating_data.append({
                "user_id": rating.user.id,
                "book_id": rating.book.id,
                "rating": rating.score or 0
            })
        
        # 获取借阅记录作为隐式反馈
        borrow_records = BorrowRecord.objects.filter(status='returned')
        for record in borrow_records:
            # 检查是否已经有评分
            has_rating = any(r.user.id == record.user.id and r.book.id == record.book.id for r in ratings)
            if not has_rating:
                rating_data.append({
                    "user_id": record.user.id,
                    "book_id": record.book.id,
                    "rating": 3  # 默认评分
                })
        
        # 创建DataFrame
        df = self.spark.createDataFrame(rating_data)
        return df
    
    def train_model(self):
        """
        训练ALS推荐模型
        
        Returns:
            ALSModel: 训练好的模型
        """
        try:
            # 获取评分数据
            ratings_df = self.get_ratings_dataframe()
            
            # 处理用户和图书ID的索引
            self.user_indexer = StringIndexer(inputCol="user_id", outputCol="user_idx")
            self.book_indexer = StringIndexer(inputCol="book_id", outputCol="book_idx")
            
            # 拟合索引器
            user_indexer_model = self.user_indexer.fit(ratings_df)
            book_indexer_model = self.book_indexer.fit(ratings_df)
            
            # 转换数据
            indexed_df = user_indexer_model.transform(ratings_df)
            indexed_df = book_indexer_model.transform(indexed_df)
            
            # 拆分训练集和测试集
            (train_df, test_df) = indexed_df.randomSplit([0.8, 0.2], seed=42)
            
            # 配置ALS模型
            als = ALS(
                maxIter=10,
                regParam=0.01,
                userCol="user_idx",
                itemCol="book_idx",
                ratingCol="rating",
                coldStartStrategy="drop"
            )
            
            # 训练模型
            self.als_model = als.fit(train_df)
            
            # 评估模型
            predictions = self.als_model.transform(test_df)
            evaluator = RegressionEvaluator(
                metricName="rmse",
                labelCol="rating",
                predictionCol="prediction"
            )
            rmse = evaluator.evaluate(predictions)
            print(f"模型训练完成，RMSE: {rmse}")
            
            return self.als_model
        except Exception as e:
            print(f"训练模型时出错: {e}")
            return None
    
    def get_recommendations(self, user_id, top_n=10):
        """
        获取用户推荐
        
        Args:
            user_id: 用户ID
            top_n: 推荐数量
            
        Returns:
            list: 推荐图书列表
        """
        try:
            if self.als_model is None:
                self.train_model()
            
            # 获取所有图书
            books = Book.objects.all()
            book_ids = [book.id for book in books]
            
            # 创建用户-图书配对数据
            user_book_data = []
            for book_id in book_ids:
                user_book_data.append({
                    "user_id": user_id,
                    "book_id": book_id
                })
            
            # 创建DataFrame
            user_book_df = self.spark.createDataFrame(user_book_data)
            
            # 转换索引
            user_indexer_model = self.user_indexer.fit(user_book_df)
            book_indexer_model = self.book_indexer.fit(user_book_df)
            
            indexed_df = user_indexer_model.transform(user_book_df)
            indexed_df = book_indexer_model.transform(indexed_df)
            
            # 预测评分
            predictions = self.als_model.transform(indexed_df)
            
            # 过滤掉已经借阅过的图书
            borrowed_book_ids = [record.book.id for record in BorrowRecord.objects.filter(user_id=user_id)]
            if borrowed_book_ids:
                predictions = predictions.filter(~col("book_id").isin(borrowed_book_ids))
            
            # 按预测评分排序并获取top_n
            top_predictions = predictions.orderBy(col("prediction").desc()).limit(top_n)
            
            # 转换为Pandas DataFrame并获取推荐的图书ID
            top_books_pd = top_predictions.select("book_id").toPandas()
            recommended_book_ids = top_books_pd["book_id"].tolist()
            
            # 获取图书详情
            recommended_books = Book.objects.filter(id__in=recommended_book_ids)
            return list(recommended_books)
        except Exception as e:
            print(f"获取推荐时出错: {e}")
            # 如果Spark推荐失败，返回基于热门图书的推荐
            return self.get_popular_books(top_n)
    
    def get_popular_books(self, top_n=10):
        """
        获取热门图书（作为备选推荐）
        
        Args:
            top_n: 推荐数量
            
        Returns:
            list: 热门图书列表
        """
        try:
            # 基于借阅次数排序
            popular_books = Book.objects.order_by('-borrow_count')[:top_n]
            return list(popular_books)
        except Exception as e:
            print(f"获取热门图书时出错: {e}")
            return []
    
    def update_model(self):
        """
        更新推荐模型
        """
        self.train_model()
        print("推荐模型已更新")
    
    def close(self):
        """
        关闭Spark会话
        """
        self.spark.stop()
        print("Spark会话已关闭")

if __name__ == "__main__":
    # 初始化Django环境
    import os
    import django
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'smart_library.settings')
    django.setup()
    
    # 测试推荐系统
    spark_cf = SparkCollaborativeFiltering()
    spark_cf.train_model()
    
    # 假设用户ID为1
    recommendations = spark_cf.get_recommendations(1)
    print(f"为用户1推荐的图书: {[book.title for book in recommendations]}")
    
    # 关闭Spark会话
    spark_cf.close()
