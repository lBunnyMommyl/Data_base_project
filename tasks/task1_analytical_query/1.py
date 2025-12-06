# Сохраните как test_query.py и запустите
import sqlite3

# Самый простой запрос
conn = sqlite3.connect('instance/vetclinic.db')
cursor = conn.cursor()

# Показать сколько услуг в базе
cursor.execute("SELECT COUNT(*) FROM services")
count = cursor.fetchone()[0]
print(f"📊 В базе {count} услуг")

# Показать 3 услуги
cursor.execute("SELECT name, price FROM services LIMIT 3")
for name, price in cursor.fetchall():
    print(f"• {name}: {price} руб.")

conn.close()