from pydantic import BaseModel, Field, validator
from typing import List, Optional

class Address(BaseModel):
    """Delivery address details"""
    street: str = Field(..., description="Street address including house number", example="No 12, Galle Road")
    city: str = Field(..., description="City name", example="Colombo")
    postal_code: str = Field(..., description="Postal/ZIP code", example="00100")

    class Config:
        schema_extra = {
            "example": {
                "street": "No 12, Galle Road",
                "city": "Colombo",
                "postal_code": "00100"
            }
        }

class OrderCreate(BaseModel):

    """Request body for creating a new delivery order"""
    items: List[str] = Field(..., description="List of item names or descriptions", example=["Laptop", "Charger"])
    addresses: List[Address] = Field(..., description="List of delivery addresses (usually 1 for single delivery)", min_items=1)

    @validator("items", pre=True)
    def coerce_items_to_list(cls, v):
        if v is None:
            return []
        if isinstance(v, str):
            return [v]
        return v

    @validator("addresses", pre=True)
    def coerce_address_to_list(cls, v):
        if v is None:
            return []
        # if a single address dict/object provided, wrap it in a list
        if isinstance(v, dict):
            return [v]
        return v

    class Config:
        schema_extra = {
            "example": {
                    "items": ["Laptop", "Charger"],
                "addresses": [
                    {
                        "street": "No 12, Galle Road",
                        "city": "Colombo",
                        "postal_code": "00100"
                    }
                ]
            }
        }


class OrderStatusUpdate(BaseModel):
    """Internal message for status updates"""
    order_id: str = Field(...)
    status: str = Field(...)
    details: Optional[str] = Field(None)

class OrderStatusResponse(BaseModel):
    """Response for GET /status/{order_id}"""
    status: str = Field(..., description="Current status", example="READY_FOR_DELIVERY")
    details: Optional[str] = Field(None, description="Details or error", example="All systems processed")


class OrderCreateResponse(BaseModel):
    """Response returned after creating an order"""
    order_id: str = Field(..., description="Created order identifier", example="f5d14e4d-f373-4199-bcfd-9d8bc4c8c608")
    message: str = Field(..., description="Human friendly message", example="Order accepted - processing started")
    order: OrderCreate = Field(..., description="The normalized order payload as received")

    class Config:
        schema_extra = {
            "example": {
                "order_id": "f5d14e4d-f373-4199-bcfd-9d8bc4c8c608",
                "message": "Order accepted - processing started",
                "order": {
                    "items": ["Laptop", "Charger"],
                    "addresses": [
                        {"street": "No 12, Galle Road", "city": "Colombo", "postal_code": "00100"}
                    ]
                }
            }
        }