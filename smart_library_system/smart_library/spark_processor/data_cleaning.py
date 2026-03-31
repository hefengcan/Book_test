from pyspark.sql import SparkSession
from pyspark.sql.functions import col, when, trim, regexp_replace, lower, to_date, lit
from pyspark.sql.types import IntegerType, DoubleType, StringType, DateType

def clean_book_data(spark, book_data):
    """
    清洗图书数据
    
    Args:
        spark: SparkSession对象
        book_data: 图书数据DataFrame
    
    Returns:
        DataFrame: 清洗后的图书数据
    """
    # 清洗图书数据
    cleaned_books = book_data \
        .withColumn("title", trim(col("title"))) \
        .withColumn("author", trim(col("author"))) \
        .withColumn("publisher", trim(col("publisher"))) \
        .withColumn("category", trim(col("category"))) \
        .withColumn("isbn", trim(col("isbn"))) \
        .withColumn("description", trim(col("description")))
    
    # 处理缺失值
    cleaned_books = cleaned_books \
        .withColumn("title", when(col("title").isNull(), "未知标题").otherwise(col("title"))) \
        .withColumn("author", when(col("author").isNull(), "未知作者").otherwise(col("author"))) \
        .withColumn("publisher", when(col("publisher").isNull(), "未知出版社").otherwise(col("publisher"))) \
        .withColumn("category", when(col("category").isNull(), "其他").otherwise(col("category")))
    
    # 转换数据类型
    cleaned_books = cleaned_books \
        .withColumn("price", col("price").cast(DoubleType())) \
        .withColumn("collection_count", col("collection_count").cast(IntegerType())) \
        .withColumn("borrow_count", col("borrow_count").cast(IntegerType())) \
        .withColumn("average_rating", col("average_rating").cast(DoubleType()))
    
    # 处理价格和借阅次数的缺失值
    cleaned_books = cleaned_books \
        .withColumn("price", when(col("price").isNull(), 0.0).otherwise(col("price"))) \
        .withColumn("collection_count", when(col("collection_count").isNull(), 0).otherwise(col("collection_count"))) \
        .withColumn("borrow_count", when(col("borrow_count").isNull(), 0).otherwise(col("borrow_count"))) \
        .withColumn("average_rating", when(col("average_rating").isNull(), 0.0).otherwise(col("average_rating")))
    
    return cleaned_books

def clean_borrow_record_data(spark, borrow_data):
    """
    清洗借阅记录数据
    
    Args:
        spark: SparkSession对象
        borrow_data: 借阅记录数据DataFrame
    
    Returns:
        DataFrame: 清洗后的借阅记录数据
    """
    # 清洗借阅记录数据
    cleaned_borrows = borrow_data \
        .withColumn("status", trim(col("status")))
    
    # 处理缺失值
    cleaned_borrows = cleaned_borrows \
        .withColumn("status", when(col("status").isNull(), "unknown").otherwise(col("status")))
    
    # 转换日期类型
    cleaned_borrows = cleaned_borrows \
        .withColumn("borrow_date", to_date(col("borrow_date")))
    
    # 处理日期缺失值
    cleaned_borrows = cleaned_borrows \
        .withColumn("borrow_date", when(col("borrow_date").isNull(), to_date(lit("2025-01-01"))).otherwise(col("borrow_date")))
    
    return cleaned_borrows

def clean_user_data(spark, user_data):
    """
    清洗用户数据
    
    Args:
        spark: SparkSession对象
        user_data: 用户数据DataFrame
    
    Returns:
        DataFrame: 清洗后的用户数据
    """
    # 清洗用户数据
    cleaned_users = user_data \
        .withColumn("username", trim(col("username"))) \
        .withColumn("email", trim(col("email"))) \
        .withColumn("name", trim(col("name")))
    
    # 处理缺失值
    cleaned_users = cleaned_users \
        .withColumn("username", when(col("username").isNull(), "user" + col("id")).otherwise(col("username"))) \
        .withColumn("email", when(col("email").isNull(), col("username") + "@example.com").otherwise(col("email"))) \
        .withColumn("name", when(col("name").isNull(), col("username")).otherwise(col("name")))
    
    return cleaned_users

def preprocess_data(spark, book_data, borrow_data, user_data):
    """
    预处理所有数据
    
    Args:
        spark: SparkSession对象
        book_data: 图书数据DataFrame
        borrow_data: 借阅记录数据DataFrame
        user_data: 用户数据DataFrame
    
    Returns:
        tuple: 清洗后的图书、借阅记录、用户数据DataFrame
    """
    # 清洗各类型数据
    cleaned_books = clean_book_data(spark, book_data)
    cleaned_borrows = clean_borrow_record_data(spark, borrow_data)
    cleaned_users = clean_user_data(spark, user_data)
    
    return cleaned_books, cleaned_borrows, cleaned_users
