import requests
import sys

# Сколько сообщений отправить (по умолчанию 100)
count = int(sys.argv[1]) if len(sys.argv) > 1 else 100

print(f"📨 Отправляю {count} тестовых сообщений...")
response = requests.get(f'http://localhost:5000/send/{count}')
print(response.text)