from fastapi import APIRouter, HTTPException
import asyncio
import pika
from app.config import RABBITMQ_URL, QUEUE_NAME

router = APIRouter()


def _get_queue_message_count():
    connection = pika.BlockingConnection(pika.URLParameters(RABBITMQ_URL))
    channel = connection.channel()
    # passive=True ensures we don't create the queue if it doesn't exist
    method = channel.queue_declare(queue=QUEUE_NAME, durable=True, passive=True)
    count = method.method.message_count
    connection.close()
    return count


@router.get("/queue_stats")
async def queue_stats():
    try:
        count = await asyncio.to_thread(_get_queue_message_count)
        return {"queue": QUEUE_NAME, "messages": count}
    except pika.exceptions.ChannelClosedByBroker:
        raise HTTPException(status_code=404, detail="Queue not found")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
