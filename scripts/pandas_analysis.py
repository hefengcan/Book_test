import pandas as pd
import json
import os
import time

# 记录开始时间
start_time = time.time()

# 加载模拟数据
file_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "borrow_records.csv")
df = pd.read_csv(file_path)

# 转换日期类型
df['borrow_date'] = pd.to_datetime(df['borrow_date'])
df['return_date'] = pd.to_datetime(df['return_date'])

# 分析1：借阅趋势（按月份）
df['month'] = df['borrow_date'].dt.month
monthly_trend = df.groupby('month').size().reset_index(name='count')
monthly_trend_list = monthly_trend.to_dict('records')

# 分析2：热门图书分类
popular_categories = df.groupby('book_category').size().reset_index(name='count')
popular_categories = popular_categories.sort_values('count', ascending=False).head(10)
popular_categories_list = popular_categories.to_dict('records')

# 分析3：平均借阅时长
avg_duration = df['duration'].mean()

# 分析4：周借阅高峰
df['day_of_week'] = df['borrow_date'].dt.dayofweek + 1  # 1-7表示周一到周日
weekly_peak = df.groupby('day_of_week').size().reset_index(name='count')
weekly_peak = weekly_peak.sort_values('day_of_week')
weekly_peak_list = weekly_peak.to_dict('records')

# 分析5：用户类型借阅分布
user_type_distribution = df.groupby('user_type').size().reset_index(name='count')
user_type_distribution_list = user_type_distribution.to_dict('records')

# 分析6：罚款情况
total_fine = df['fine_amount'].sum()

# 分析7：各分类的平均借阅时长
category_avg_duration = df.groupby('book_category')['duration'].mean().reset_index(name='avg_duration')
category_avg_duration = category_avg_duration.sort_values('avg_duration', ascending=False)
category_avg_duration_list = category_avg_duration.to_dict('records')

# 保存分析结果为JSON
analysis_results = {
    "monthly_trend": monthly_trend_list,
    "popular_categories": popular_categories_list,
    "average_duration": float(avg_duration),
    "weekly_peak": weekly_peak_list,
    "user_type_distribution": user_type_distribution_list,
    "total_fine": float(total_fine),
    "category_avg_duration": category_avg_duration_list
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
