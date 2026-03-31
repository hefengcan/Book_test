from pyspark.sql import SparkSession
from pyspark.sql.functions import col, count, avg, sum, year, round, desc
import json
import os

# 初始化Spark会话
spark = SparkSession.builder.appName("GoodbooksAnalysis").getOrCreate()
print("Spark会话初始化成功")

# 加载Goodbooks-10K数据
file_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "goodbooks-10k", "books.csv")
df = spark.read.csv(file_path, header=True, inferSchema=True)
print(f"数据加载完成，共 {df.count()} 条记录")

# 数据预处理
df = df.withColumn("average_rating", col("average_rating").cast("double"))
df = df.withColumn("ratings_count", col("ratings_count").cast("integer"))
df = df.withColumn("original_publication_year", col("original_publication_year").cast("integer"))

# 分析1：图书评分分布
print("分析1：图书评分分布")
rating_distribution = df.groupBy(round(col("average_rating"), 1).alias("rating")) \
    .count() \
    .orderBy("rating") \
    .collect()

# 分析2：语言代码分布
print("分析2：语言代码分布")
language_distribution = df.groupBy("language_code") \
    .count() \
    .orderBy(desc("count")) \
    .limit(10) \
    .collect()

# 分析3：作者分布（Top 10）
print("分析3：作者分布")
author_distribution = df.groupBy("authors") \
    .count() \
    .orderBy(desc("count")) \
    .limit(10) \
    .collect()

# 分析4：出版年份趋势
print("分析4：出版年份趋势")
year_trend = df.filter(col("original_publication_year") > 0) \
    .groupBy("original_publication_year") \
    .count() \
    .orderBy("original_publication_year") \
    .collect()

# 分析5：热门图书（按评分）
print("分析5：热门图书（按评分）")
top_rated_books = df.orderBy(desc("average_rating"), desc("ratings_count")) \
    .select("title", "authors", "average_rating", "ratings_count", "original_publication_year") \
    .limit(10) \
    .collect()

# 分析6：热门图书（按评价数）
print("分析6：热门图书（按评价数）")
most_rated_books = df.orderBy(desc("ratings_count"), desc("average_rating")) \
    .select("title", "authors", "average_rating", "ratings_count", "original_publication_year") \
    .limit(10) \
    .collect()

# 分析7：评分与评价数的关系
print("分析7：评分与评价数的关系")
rating_count_relation = df.filter(col("ratings_count") > 1000) \
    .groupBy(round(col("average_rating"), 1).alias("rating")) \
    .agg(avg("ratings_count").alias("avg_ratings_count"), count("*").alias("book_count")) \
    .orderBy("rating") \
    .collect()

# 分析8：平均评分统计
print("分析8：平均评分统计")
average_rating_stats = df.agg(
    avg("average_rating").alias("overall_average_rating"),
    count("*").alias("total_books"),
    sum("ratings_count").alias("total_ratings")
).collect()[0]

# 分析9：高评分图书占比
print("分析9：高评分图书占比")
high_rated_books = df.filter(col("average_rating") >= 4.0).count()
low_rated_books = df.filter(col("average_rating") < 3.0).count()

# 保存分析结果为JSON
analysis_results = {
    "summary": {
        "total_books": average_rating_stats["total_books"],
        "total_ratings": average_rating_stats["total_ratings"],
        "overall_average_rating": float(average_rating_stats["overall_average_rating"]),
        "high_rated_books": high_rated_books,
        "low_rated_books": low_rated_books,
        "high_rated_percentage": round((high_rated_books / average_rating_stats["total_books"]) * 100, 2)
    },
    "rating_distribution": [
        {"rating": float(row["rating"]), "count": row["count"]} 
        for row in rating_distribution
    ],
    "language_distribution": [
        {"language": row["language_code"], "count": row["count"]} 
        for row in language_distribution
    ],
    "author_distribution": [
        {"author": row["authors"], "count": row["count"]} 
        for row in author_distribution
    ],
    "year_trend": [
        {"year": row["original_publication_year"], "count": row["count"]} 
        for row in year_trend
    ],
    "top_rated_books": [
        {
            "title": row["title"],
            "authors": row["authors"],
            "average_rating": float(row["average_rating"]),
            "ratings_count": row["ratings_count"],
            "publication_year": row["original_publication_year"]
        } 
        for row in top_rated_books
    ],
    "most_rated_books": [
        {
            "title": row["title"],
            "authors": row["authors"],
            "average_rating": float(row["average_rating"]),
            "ratings_count": row["ratings_count"],
            "publication_year": row["original_publication_year"]
        } 
        for row in most_rated_books
    ],
    "rating_count_relation": [
        {
            "rating": float(row["rating"]),
            "avg_ratings_count": float(row["avg_ratings_count"]),
            "book_count": row["book_count"]
        } 
        for row in rating_count_relation
    ],
    "analysis_dimensions": [
        "图书评分分布",
        "语言代码分布",
        "作者分布",
        "出版年份趋势",
        "热门图书（按评分）",
        "热门图书（按评价数）",
        "评分与评价数的关系",
        "平均评分统计",
        "高评分图书占比"
    ]
}

# 保存分析结果
save_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "goodbooks_analysis_results.json")
with open(save_path, "w", encoding="utf-8") as f:
    json.dump(analysis_results, f, ensure_ascii=False, indent=2)

print(f"\nGoodbooks-10K数据分析完成，结果已保存到 {save_path}")
print("\n分析摘要：")
print(f"- 总图书数: {average_rating_stats['total_books']}")
print(f"- 总评价数: {average_rating_stats['total_ratings']}")
print(f"- 总体平均评分: {round(float(average_rating_stats['overall_average_rating']), 2)}")
print(f"- 高评分图书(≥4.0): {high_rated_books} 本 ({round((high_rated_books / average_rating_stats['total_books']) * 100, 2)}%)")
print(f"- 低评分图书(<3.0): {low_rated_books} 本")

spark.stop()
print("\nSpark会话已停止")