import pandas as pd
import json
import os

# 加载Goodbooks-10K数据
file_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "goodbooks-10k", "books.csv")
df = pd.read_csv(file_path)
print(f"数据加载完成，共 {len(df)} 条记录")

# 数据预处理
df['average_rating'] = pd.to_numeric(df['average_rating'], errors='coerce')
df['ratings_count'] = pd.to_numeric(df['ratings_count'], errors='coerce')
df['original_publication_year'] = pd.to_numeric(df['original_publication_year'], errors='coerce')

# 分析1：图书评分分布
print("分析1：图书评分分布")
rating_distribution = df.groupby(df['average_rating'].round(1)).size().reset_index(name='count')
rating_distribution = rating_distribution.sort_values('average_rating')

# 分析2：语言代码分布
print("分析2：语言代码分布")
language_distribution = df['language_code'].value_counts().head(10).reset_index()
language_distribution.columns = ['language_code', 'count']

# 分析3：作者分布（Top 10）
print("分析3：作者分布")
author_distribution = df['authors'].value_counts().head(10).reset_index()
author_distribution.columns = ['authors', 'count']

# 分析4：出版年份趋势
print("分析4：出版年份趋势")
year_trend = df[df['original_publication_year'] > 0].groupby('original_publication_year').size().reset_index(name='count')
year_trend = year_trend.sort_values('original_publication_year')

# 分析5：热门图书（按评分）
print("分析5：热门图书（按评分）")
top_rated_books = df.sort_values(['average_rating', 'ratings_count'], ascending=False).head(10)
top_rated_books = top_rated_books[['title', 'authors', 'average_rating', 'ratings_count', 'original_publication_year']]

# 分析6：热门图书（按评价数）
print("分析6：热门图书（按评价数）")
most_rated_books = df.sort_values(['ratings_count', 'average_rating'], ascending=False).head(10)
most_rated_books = most_rated_books[['title', 'authors', 'average_rating', 'ratings_count', 'original_publication_year']]

# 分析7：评分与评价数的关系
print("分析7：评分与评价数的关系")
rating_count_relation = df[df['ratings_count'] > 1000].groupby(df['average_rating'].round(1)).agg(
    avg_ratings_count=('ratings_count', 'mean'),
    book_count=('ratings_count', 'count')
).reset_index()
rating_count_relation = rating_count_relation.sort_values('average_rating')

# 分析8：平均评分统计
print("分析8：平均评分统计")
overall_average_rating = df['average_rating'].mean()
total_books = len(df)
total_ratings = df['ratings_count'].sum()

# 分析9：高评分图书占比
print("分析9：高评分图书占比")
high_rated_books = len(df[df['average_rating'] >= 4.0])
low_rated_books = len(df[df['average_rating'] < 3.0])
high_rated_percentage = (high_rated_books / total_books) * 100

# 保存分析结果为JSON
analysis_results = {
    "summary": {
        "total_books": total_books,
        "total_ratings": int(total_ratings),
        "overall_average_rating": round(overall_average_rating, 2),
        "high_rated_books": high_rated_books,
        "low_rated_books": low_rated_books,
        "high_rated_percentage": round(high_rated_percentage, 2)
    },
    "rating_distribution": [
        {"rating": row['average_rating'], "count": row['count']} 
        for _, row in rating_distribution.iterrows()
    ],
    "language_distribution": [
        {"language": row['language_code'], "count": row['count']} 
        for _, row in language_distribution.iterrows()
    ],
    "author_distribution": [
        {"author": row['authors'], "count": row['count']} 
        for _, row in author_distribution.iterrows()
    ],
    "year_trend": [
        {"year": int(row['original_publication_year']), "count": row['count']} 
        for _, row in year_trend.iterrows()
    ],
    "top_rated_books": [
        {
            "title": row['title'],
            "authors": row['authors'],
            "average_rating": float(row['average_rating']),
            "ratings_count": int(row['ratings_count']),
            "publication_year": int(row['original_publication_year']) if pd.notna(row['original_publication_year']) else None
        } 
        for _, row in top_rated_books.iterrows()
    ],
    "most_rated_books": [
        {
            "title": row['title'],
            "authors": row['authors'],
            "average_rating": float(row['average_rating']),
            "ratings_count": int(row['ratings_count']),
            "publication_year": int(row['original_publication_year']) if pd.notna(row['original_publication_year']) else None
        } 
        for _, row in most_rated_books.iterrows()
    ],
    "rating_count_relation": [
        {
            "rating": row['average_rating'],
            "avg_ratings_count": float(row['avg_ratings_count']),
            "book_count": int(row['book_count'])
        } 
        for _, row in rating_count_relation.iterrows()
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
print(f"- 总图书数: {total_books}")
print(f"- 总评价数: {int(total_ratings)}")
print(f"- 总体平均评分: {round(overall_average_rating, 2)}")
print(f"- 高评分图书(≥4.0): {high_rated_books} 本 ({round(high_rated_percentage, 2)}%)")
print(f"- 低评分图书(<3.0): {low_rated_books} 本")

print("\n分析完成！")