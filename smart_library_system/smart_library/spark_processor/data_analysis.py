from pyspark.sql import SparkSession
from pyspark.sql.functions import col, count, sum, avg, max, min, month, year, dayofweek, date_format, window, desc, asc
from pyspark.sql.window import Window
import pandas as pd

def analyze_borrowing_trends(spark, borrow_data):
    """
    分析借阅趋势
    
    Args:
        spark: SparkSession对象
        borrow_data: 借阅记录数据DataFrame
    
    Returns:
        dict: 包含各种趋势分析结果
    """
    # 月度借阅趋势
    monthly_trends = borrow_data \
        .withColumn("year", year(col("borrow_date"))) \
        .withColumn("month", month(col("borrow_date"))) \
        .groupBy("year", "month") \
        .agg(count("id").alias("borrow_count")) \
        .orderBy("year", "month")
    
    # 周度借阅趋势
    weekly_trends = borrow_data \
        .withColumn("weekday", dayofweek(col("borrow_date"))) \
        .groupBy("weekday") \
        .agg(count("id").alias("borrow_count")) \
        .orderBy("weekday")
    
    # 图书借阅排名
    book_borrow_ranking = borrow_data \
        .groupBy("book_id") \
        .agg(count("id").alias("borrow_count")) \
        .orderBy(desc("borrow_count"))
    
    # 用户借阅活跃度
    user_activity = borrow_data \
        .groupBy("user_id") \
        .agg(count("id").alias("borrow_count")) \
        .orderBy(desc("borrow_count"))
    
    return {
        "monthly_trends": monthly_trends,
        "weekly_trends": weekly_trends,
        "book_borrow_ranking": book_borrow_ranking,
        "user_activity": user_activity
    }

def analyze_user_behavior(spark, user_data, borrow_data):
    """
    分析用户行为
    
    Args:
        spark: SparkSession对象
        user_data: 用户数据DataFrame
        borrow_data: 借阅记录数据DataFrame
    
    Returns:
        dict: 用户行为分析结果
    """
    # 用户借阅统计
    user_stats = borrow_data \
        .groupBy("user_id") \
        .agg(
            count("id").alias("total_borrows"),
            countDistinct("book_id").alias("unique_books")
        )
    
    # 关联用户信息
    user_behavior = user_stats.join(user_data, on="user_id", how="left")
    
    return {
        "user_behavior": user_behavior
    }

def analyze_book_value(spark, book_data, borrow_data):
    """
    分析图书价值
    
    Args:
        spark: SparkSession对象
        book_data: 图书数据DataFrame
        borrow_data: 借阅记录数据DataFrame
    
    Returns:
        dict: 图书价值分析结果
    """
    # 计算每本书的借阅次数
    book_borrows = borrow_data \
        .groupBy("book_id") \
        .agg(count("id").alias("borrow_count"))
    
    # 关联图书信息
    book_value = book_borrows.join(book_data, on="id", how="right") \
        .withColumn("borrow_count", when(col("borrow_count").isNull(), 0).otherwise(col("borrow_count")))
    
    # 计算价值指标（借阅次数/价格）
    book_value = book_value \
        .withColumn("value_index", when(col("price") > 0, col("borrow_count") / col("price")).otherwise(0))
    
    # 按价值指标排序
    book_value_ranking = book_value \
        .orderBy(desc("value_index"))
    
    return {
        "book_value_ranking": book_value_ranking
    }

def analyze_category_distribution(spark, book_data, borrow_data):
    """
    分析图书分类分布
    
    Args:
        spark: SparkSession对象
        book_data: 图书数据DataFrame
        borrow_data: 借阅记录数据DataFrame
    
    Returns:
        dict: 分类分布分析结果
    """
    # 计算每个分类的图书数量
    category_book_count = book_data \
        .groupBy("category") \
        .agg(count("id").alias("book_count"))
    
    # 计算每个分类的借阅次数
    category_borrow_count = borrow_data \
        .join(book_data, on="book_id", how="left") \
        .groupBy("category") \
        .agg(count("id").alias("borrow_count"))
    
    # 关联两个结果
    category_analysis = category_book_count.join(category_borrow_count, on="category", how="outer") \
        .withColumn("borrow_count", when(col("borrow_count").isNull(), 0).otherwise(col("borrow_count")))
    
    return {
        "category_analysis": category_analysis
    }

def generate_dashboard_data(spark, book_data, borrow_data, user_data):
    """
    生成仪表盘数据
    
    Args:
        spark: SparkSession对象
        book_data: 图书数据DataFrame
        borrow_data: 借阅记录数据DataFrame
        user_data: 用户数据DataFrame
    
    Returns:
        dict: 仪表盘数据
    """
    # 总图书数
    total_books = book_data.count()
    
    # 总用户数
    total_users = user_data.count()
    
    # 总借阅量
    total_borrows = borrow_data.count()
    
    # 平均借阅次数
    avg_borrows_per_user = borrow_data \
        .groupBy("user_id") \
        .agg(count("id").alias("borrow_count")) \
        .agg(avg("borrow_count")) \
        .first()[0]
    
    # 热门图书
    hot_books = borrow_data \
        .groupBy("book_id") \
        .agg(count("id").alias("borrow_count")) \
        .join(book_data, on="id", how="left") \
        .orderBy(desc("borrow_count")) \
        .limit(10)
    
    return {
        "total_books": total_books,
        "total_users": total_users,
        "total_borrows": total_borrows,
        "avg_borrows_per_user": avg_borrows_per_user,
        "hot_books": hot_books
    }

# 添加缺失的导入
from pyspark.sql.functions import countDistinct
