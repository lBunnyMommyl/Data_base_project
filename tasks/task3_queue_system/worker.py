import pika
import json
import time
import sys
import uuid

# Каждому воркеру уникальный ID
worker_id = str(uuid.uuid4())[:8]
print(f"👷 Воркер {worker_id} запускается...")

# Подключение к RabbitMQ
connection = pika.BlockingConnection(
    pika.ConnectionParameters('localhost')
)
channel = connection.channel()
channel.queue_declare(queue='vet_queue', durable=True)

def process_message(ch, method, properties, body):
    """Обрабатывает одно сообщение"""
    message = json.loads(body)
    
    print(f"[{worker_id}] 📝 Обрабатываю: {message['client']} ({message['id']})")
    
    # Имитация работы (0.5-1.5 секунды)
    time.sleep(0.5)
    
    # Подтверждаем обработку
    ch.basic_ack(delivery_tag=method.delivery_tag)
    print(f"[{worker_id}] ✅ Готово: {message['client']}")

# Настройка
channel.basic_qos(prefetch_count=1)  # По 1 сообщению на воркер
channel.basic_consume(
    queue='vet_queue',
    on_message_callback=process_message
)

print(f"👷 Воркер {worker_id} готов. Жду сообщения...")
print("   (Ctrl+C для остановки)")

# Бесконечный цикл обработки
try:
    channel.start_consuming()
except KeyboardInterrupt:
    print(f"\n👋 Воркер {worker_id} остановлен")
    connection.close()