from fastapi import WebSocket
from typing import Dict

active_connections: Dict[str, WebSocket] = {}

async def broadcast_update(order_id: str, status: str, details: str = ""):
    if order_id in active_connections:
        ws = active_connections[order_id]
        try:
            await ws.send_json({
                "order_id": order_id,
                "status": status,
                "details": details
            })
        except:
            pass  # connection closed