from flask import Flask
import pika
import json
import time

app = Flask(__name__)

def send_to_rabbitmq(count):
    """Отправляет сообщения в RabbitMQ"""
    connection = pika.BlockingConnection(
        pika.ConnectionParameters('localhost')
    )
    channel = connection.channel()
    channel.queue_declare(queue='vet_queue', durable=True)
    
    for i in range(count):
        message = {
            'id': f"{int(time.time())}_{i}",
            'client': f"Клиент_{i}",
            'service': 'Осмотр'
        }
        channel.basic_publish(
            exchange='',
            routing_key='vet_queue',
            body=json.dumps(message)
        )
        print(f"📤 Отправлено: {message['id']}")
    
    connection.close()
    return f"✅ Отправлено {count} сообщений"

@app.route('/')
def home():
    return """
    <h1>🐇 RabbitMQ тест</h1>
    <button onclick="send(10)">10 запросов</button>
    <button onclick="send(100)">100 запросов</button>
    <button onclick="send(500)">500 запросов</button>
    <script>
        function send(n) {
            fetch('/send/'+n).then(r => r.text()).then(alert);
        }
    </script>
    """

@app.route('/send/<int:n>')
def send(n):
    return send_to_rabbitmq(n)

if __name__ == '__main__':
    print("🌐 Сервер: http://localhost:5000")
    app.run(debug=True, port=5000)