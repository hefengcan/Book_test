import sqlite3
import os

# 数据库文件路径列表
db_paths = [
    r'A:\Book_test\backend\app\library.db',
    r'A:\Book_test\backend\instance\library.db',
    r'A:\Book_test\backend\library.db'
]

# 要删除的表
tables_to_drop = [
    'category'
]

print("开始删除category表...")

# 遍历每个数据库文件
for db_path in db_paths:
    # 检查数据库文件是否存在
    if not os.path.exists(db_path):
        print(f"数据库文件不存在: {db_path}")
        continue
    
    print(f"\n连接到数据库: {db_path}")
    
    # 连接到SQLite数据库
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # 先检查表是否存在
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='category';")
    if cursor.fetchone():
        print("发现category表，准备删除...")
    else:
        print("category表不存在，跳过...")
    
    # 遍历删除每个表
    for table in tables_to_drop:
        try:
            cursor.execute(f"DROP TABLE IF EXISTS {table};")
            print(f"已删除表: {table}")
        except Exception as e:
            print(f"删除表 {table} 时出错: {e}")
    
    # 再次检查表是否存在
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='category';")
    if cursor.fetchone():
        print("警告: category表仍存在！")
    else:
        print("确认: category表已删除！")
    
    # 提交更改
    conn.commit()
    
    # 关闭连接
    conn.close()
    print(f"数据库 {db_path} 操作完成！")

print("\n所有数据库操作完成！")