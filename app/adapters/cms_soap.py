import asyncio
import random

async def call_cms(order_data):
    await asyncio.sleep(1.2)  # simulate network delay
    if random.random() < 0.1:
        raise Exception("CMS SOAP timeout (simulated)")
    return {"status": "accepted", "contract_id": "CON-12345"}