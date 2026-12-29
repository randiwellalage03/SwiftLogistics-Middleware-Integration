from fastapi import APIRouter, BackgroundTasks, HTTPException
from app.models import OrderCreate, OrderStatusUpdate, OrderCreateResponse
from app.services.order_orchestrator import process_order
import uuid

router = APIRouter()

@router.post("/orders", response_model=OrderCreateResponse)
async def create_order(order: OrderCreate, background_tasks: BackgroundTasks):
    order_id = str(uuid.uuid4())
    
    # Start async processing
    background_tasks.add_task(process_order, order_id, order)
    
    return {"order_id": order_id, "message": "Order accepted - processing started", "order": order.dict()}