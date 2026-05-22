import sqlite3
conn = sqlite3.connect('database/store.db') 
for r in conn.execute('SELECT * FROM users'):
    print(r)