import sqlite3

# 连接到 SQLite 数据库
# 数据库文件是 xiaoyuanpaotui.db，如果文件不存在，会自动在当前目录创建:
conn = sqlite3.connect('./xiaoyuanpaotui.db')

# 创建一个 Cursor 对象并使用它执行 SQL 查询
cursor = conn.cursor()

# 执行一个查询
cursor.execute("SELECT * FROM users")

# 获取查询结果
rows = cursor.fetchall()

for row in rows:
    print(row)

# 关闭连接
conn.close()