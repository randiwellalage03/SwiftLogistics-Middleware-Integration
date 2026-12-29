import asyncio
import random

async def send_to_wms(order_id: str, order_data):
    await asyncio.sleep(1.0)
    if random.random() < 0.15:
        raise Exception("WMS TCP connection refused (simulated)")
    return {"ack": True, "warehouse_slot": "A-12"}