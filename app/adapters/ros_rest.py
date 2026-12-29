import asyncio
import random

async def call_ros(order_data):
    await asyncio.sleep(0.8)
    if random.random() < 0.05:
        raise Exception("ROS service unavailable")
    return {"route_id": "ROUTE-789", "estimated_time": "2h 15min"}