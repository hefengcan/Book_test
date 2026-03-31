import findspark
import os
from pyspark.sql import SparkSession

# 初始化Spark
findspark.init()

def get_spark_session(app_name="BookBorrowingSystem", master="local[*]"):
    """
    获取或创建Spark会话
    
    Args:
        app_name: Spark应用名称
        master: Spark master URL
    
    Returns:
        SparkSession: Spark会话对象
    """
    # 创建Spark会话
    spark = SparkSession.builder \
        .appName(app_name) \
        .master(master) \
        .config("spark.executor.memory", "2g") \
        .config("spark.driver.memory", "1g") \
        .config("spark.sql.shuffle.partitions", "4") \
        .config("spark.hadoop.fs.defaultFS", "file:///") \
        .getOrCreate()
    
    return spark

def stop_spark_session(spark):
    """
    停止Spark会话
    
    Args:
        spark: SparkSession对象
    """
    if spark:
        spark.stop()
        print("Spark会话已停止")
