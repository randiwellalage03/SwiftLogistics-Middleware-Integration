from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.staticfiles import StaticFiles
import threading
import asyncio
from app.routers import order
from app.routers import metrics
from app.messaging.rabbitmq import start_rabbitmq_consumer
from app.websocket.connection import active_connections

from app.models import OrderStatusResponse
app = FastAPI(title="SwiftLogistics Middleware Prototype")

app.include_router(order.router, prefix="/api")
app.include_router(metrics.router, prefix="/api")

# Mount simple static client
app.mount("/static", StaticFiles(directory="static"), name="static")



@app.on_event("startup")
async def startup_event():
    main_loop = asyncio.get_running_loop()
    def run_consumer():
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            loop.run_until_complete(start_rabbitmq_consumer(main_loop))
        finally:
            loop.close()

    thread = threading.Thread(target=run_consumer, daemon=True)
    thread.start()
    print("Consumer thread started")  # ← add this for debug



@app.get("/status/{order_id}", response_model=OrderStatusResponse)
async def get_status(order_id: str):
    return order_statuses.get(
        order_id,
        {"status": "NOT_FOUND", "details": "Order not processed yet"}
    )

# WebSocket endpoint for real-time updates
@app.websocket("/ws/status/{order_id}")
async def websocket_endpoint(websocket: WebSocket, order_id: str):
    await websocket.accept()
    active_connections[order_id] = websocket
    try:
        while True:
            await websocket.receive_text()  # keep connection alive
    except WebSocketDisconnect:
        del active_connections[order_id]