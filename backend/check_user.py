import sqlite3

# 连接数据库
conn = sqlite3.connect('app/library.db')
cursor = conn.cursor()

# 检查用户表结构
print('用户表结构:')
cursor.execute('PRAGMA table_info(user)')
columns = cursor.fetchall()
for column in columns:
    print(f'字段: {column[1]}, 类型: {column[2]}')

# 检查用户数据
print('\n用户数据:')
cursor.execute('SELECT id, username, password, role, status FROM user')
users = cursor.fetchall()
for user in users:
    print(f'ID: {user[0]}, 用户名: {user[1]}, 角色: {user[3]}, 状态: {user[4]}')

conn.close()
