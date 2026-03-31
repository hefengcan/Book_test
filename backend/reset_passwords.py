from werkzeug.security import generate_password_hash
import sqlite3

# 连接数据库
conn = sqlite3.connect('app/library.db')
cursor = conn.cursor()

# 重置用户密码为 '123456'
users = ['admin', 'user01', 'user02', 'user03', 'user04', 'user05', 'zhangsan']

for username in users:
    # 生成新的密码哈希
    hashed_password = generate_password_hash('123456')
    
    # 更新数据库
    cursor.execute('UPDATE user SET password = ? WHERE username = ?', (hashed_password, username))
    print(f"已重置用户 {username} 的密码为 '123456'")

# 提交更改
conn.commit()
print("\n密码重置完成！")

# 检查更新后的密码格式
cursor.execute('SELECT id, username, password FROM user WHERE username IN (?, ?, ?, ?, ?, ?, ?)', users)
updated_users = cursor.fetchall()

print("\n更新后的密码格式:")
for user in updated_users:
    print(f"用户名: {user[1]}, 密码前缀: {user[2][:20]}...")

conn.close()