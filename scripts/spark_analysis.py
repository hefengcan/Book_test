import pandas as pd
import json
import os
import time

# 记录开始时间
start_time = time.time()

# 加载模拟数据
file_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "borrow_records.csv")
df = pd.read_csv(file_path)
print(f"数据加载完成，共 {len(df)} 条记录")

# 数据预处理
df['borrow_date'] = pd.to_datetime(df['borrow_date'])
df['return_date'] = pd.to_datetime(df['return_date'])
df['duration'] = df['duration'].astype(int)
df['fine_amount'] = df['fine_amount'].astype(float)
df['year'] = df['borrow_date'].dt.year
df['week'] = df['borrow_date'].dt.isocalendar().week
df['month'] = df['borrow_date'].dt.month
df['day_of_week'] = df['borrow_date'].dt.dayofweek + 1  # 1-7表示周一到周日

# 分析1：借阅趋势（按月份）
monthly_trend = df.groupby(['year', 'month']).size().reset_index(name='count')
monthly_trend = monthly_trend.sort_values(['year', 'month'])

# 分析2：热门图书分类
popular_categories = df.groupby('book_category').size().reset_index(name='count')
popular_categories = popular_categories.sort_values('count', ascending=False).head(10)

# 分析3：平均借阅时长
avg_duration = df['duration'].mean()

# 分析4：周借阅高峰
weekly_peak = df.groupby('day_of_week').size().reset_index(name='count')
weekly_peak = weekly_peak.sort_values('day_of_week')

# 分析5：用户类型借阅分布
user_type_distribution = df.groupby('user_type').agg(
    count=('user_type', 'size'),
    avg_duration=('duration', 'mean'),
    total_fine=('fine_amount', 'sum')
).reset_index()

# 分析6：罚款情况
fine_stats = {
    'total_fine': df['fine_amount'].sum(),
    'fine_count': len(df[df['fine_amount'] > 0]),
    'avg_fine': df[df['fine_amount'] > 0]['fine_amount'].mean() if len(df[df['fine_amount'] > 0]) > 0 else 0
}

# 分析7：各分类的平均借阅时长
category_avg_duration = df.groupby('book_category').agg(
    avg_duration=('duration', 'mean'),
    borrow_count=('book_category', 'size'),
    total_fine=('fine_amount', 'sum')
).reset_index()
category_avg_duration = category_avg_duration.sort_values('avg_duration', ascending=False)

# 分析8：计算每个用户的借阅次数和平均时长
user_stats = df.groupby('user_id').agg(
    borrow_count=('user_id', 'size'),
    total_duration=('duration', 'sum'),
    total_fine=('fine_amount', 'sum')
).reset_index()
user_stats['avg_duration'] = user_stats['total_duration'] / user_stats['borrow_count']
user_stats = user_stats[['user_id', 'borrow_count', 'avg_duration', 'total_fine']]
user_stats = user_stats.sort_values('borrow_count', ascending=False).head(10)

# 分析9：借阅频率分析（按周）
weekly_frequency = df.groupby(['year', 'week']).size().reset_index(name='count')
weekly_frequency = weekly_frequency.sort_values(['year', 'week'])

# 保存分析结果为JSON
analysis_results = {
    "monthly_trend": [
        {"year": int(row["year"]), "month": int(row["month"]), "count": int(row["count"])}
        for _, row in monthly_trend.iterrows()
    ],
    "popular_categories": [
        {"category": row["book_category"], "count": int(row["count"])}
        for _, row in popular_categories.iterrows()
    ],
    "average_duration": float(avg_duration),
    "weekly_peak": [
        {"day": int(row["day_of_week"]), "count": int(row["count"])}
        for _, row in weekly_peak.iterrows()
    ],
    "user_type_distribution": [
        {
            "type": row["user_type"], 
            "count": int(row["count"]),
            "avg_duration": float(row["avg_duration"]),
            "total_fine": float(row["total_fine"]) if pd.notna(row["total_fine"]) else 0.0
        }
        for _, row in user_type_distribution.iterrows()
    ],
    "fine_stats": {
        "total_fine": float(fine_stats["total_fine"]),
        "fine_count": int(fine_stats["fine_count"]),
        "avg_fine": float(fine_stats["avg_fine"]) if pd.notna(fine_stats["avg_fine"]) else 0.0
    },
    "category_avg_duration": [
        {
            "category": row["book_category"], 
            "avg_duration": float(row["avg_duration"]),
            "borrow_count": int(row["borrow_count"]),
            "total_fine": float(row["total_fine"]) if pd.notna(row["total_fine"]) else 0.0
        }
        for _, row in category_avg_duration.iterrows()
    ],
    "top_users": [
        {
            "user_id": int(row["user_id"]),
            "borrow_count": int(row["borrow_count"]),
            "avg_duration": float(row["avg_duration"]),
            "total_fine": float(row["total_fine"])
        }
        for _, row in user_stats.iterrows()
    ],
    "weekly_frequency": [
        {"year": int(row["year"]), "week": int(row["week"]), "count": int(row["count"])}
        for _, row in weekly_frequency.iterrows()
    ],
    "spark_features": [
        "使用Pandas进行数据处理",
        "支持本地数据处理",
        "内置多种聚合函数",
        "优化的执行效率",
        "易于使用的API",
        "广泛的社区支持"
    ]
}

# 保存分析结果
save_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "analysis_results.json")
with open(save_path, "w", encoding="utf-8") as f:
    json.dump(analysis_results, f, ensure_ascii=False, indent=2)

# 计算执行时间
end_time = time.time()
execution_time = end_time - start_time

print(f"分析完成，结果已保存到 {save_path}")
print(f"执行时间: {execution_time:.2f} 秒")
print("分析包含以下维度：")
print("1. 月度借阅趋势")
print("2. 热门图书分类")
print("3. 平均借阅时长")
print("4. 周借阅高峰")
print("5. 用户类型借阅分布")
print("6. 罚款情况分析")
print("7. 各分类平均借阅时长")
print("8. top10用户分析")
print("9. 周借阅频率分析")
