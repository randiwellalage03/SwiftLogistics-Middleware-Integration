import pika
import asyncio
import json
from app.config import RABBITMQ_URL, QUEUE_NAME
from app.state import order_statuses
from app.websocket.connection import active_connections, broadcast_update

async def publish_update(order_id: str, status: str, details: str = ""):
    """Publish a message to RabbitMQ in a thread to avoid blocking the event loop."""
    def _sync_publish():
        connection = pika.BlockingConnection(pika.URLParameters(RABBITMQ_URL))
        channel = connection.channel()
        channel.queue_declare(queue=QUEUE_NAME, durable=True)

        message = json.dumps({
            "order_id": order_id,
            "status": status,
            "details": details
        })

        channel.basic_publish(
            exchange='',
            routing_key=QUEUE_NAME,
            body=message,
            properties=pika.BasicProperties(delivery_mode=2)  # persistent
        )
        connection.close()

    await asyncio.to_thread(_sync_publish)

async def start_rabbitmq_consumer(main_loop):
    connection = pika.BlockingConnection(pika.URLParameters(RABBITMQ_URL))
    channel = connection.channel()
    channel.queue_declare(queue=QUEUE_NAME, durable=True)

    def callback(ch, method, properties, body):
        data = json.loads(body)
        order_id = data["order_id"]
        status = data["status"]

        # Update in-memory store
        if order_id in order_statuses:
            order_statuses[order_id]["status"] = status
            order_statuses[order_id]["details"] = data.get("details", "")

        # Broadcast via WebSocket on the main event loop
        asyncio.run_coroutine_threadsafe(
            broadcast_update(order_id, status, data.get("details", "")),
            main_loop
        )

        ch.basic_ack(delivery_tag=method.delivery_tag)

    channel.basic_consume(queue=QUEUE_NAME, on_message_callback=callback)
    channel.start_consuming()  # blocks thread