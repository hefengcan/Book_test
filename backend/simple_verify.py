import sqlite3
import os

# 数据库文件路径
db_path = r'A:\Book_test\backend\app\library.db'

if not os.path.exists(db_path):
    print(f"数据库文件不存在: {db_path}")
    exit(1)

print(f"检查数据库: {db_path}")

conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# 获取所有表
cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
tables = cursor.fetchall()

print("现有表:")
for table in tables:
    table_name = table[0]
    print(f"- {table_name}")
    
    # 获取表的列信息
    cursor.execute(f"PRAGMA table_info({table_name});")
    columns = cursor.fetchall()
    column_names = [column[1] for column in columns]
    print(f"  字段: {', '.join(column_names)}")

conn.close()
print("\n检查完成！")