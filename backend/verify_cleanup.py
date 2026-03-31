import sqlite3
import os

# 数据库文件路径列表
db_paths = [
    r'A:\Book_test\backend\app\library.db',
    r'A:\Book_test\backend\instance\library.db',
    r'A:\Book_test\backend\library.db'
]

def check_database_structure(db_path):
    """检查数据库结构"""
    if not os.path.exists(db_path):
        print(f"数据库文件不存在: {db_path}")
        return
    
    print(f"\n检查数据库: {db_path}")
    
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

print("验证数据库清理结果...")
print("=" * 80)

for db_path in db_paths:
    check_database_structure(db_path)

print("=" * 80)
print("验证完成！")