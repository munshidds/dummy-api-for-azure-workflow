from fastapi import FastAPI
from pydantic import BaseModel
from typing import Optional
import random
from datetime import datetime, timedelta

app = FastAPI(title="Dummy Product Status API", version="1.0.0")


class OrderRequest(BaseModel):
    order_id: str
    product_name: Optional[str] = None


class ProductStatus(BaseModel):
    order_id: str
    product_name: str
    status: str
    progress_percentage: int
    current_phase: str
    estimated_completion: str
    last_updated: str
    message: str


# Dummy data storage (in-memory)
PRODUCT_STATUSES = {
    "pending": {"phase": "Planning", "progress_range": (0, 20)},
    "in_progress": {"phase": "Development", "progress_range": (21, 80)},
    "review": {"phase": "Testing", "progress_range": (81, 95)},
    "completed": {"phase": "Deployed", "progress_range": (100, 100)},
    "on_hold": {"phase": "On Hold", "progress_range": (0, 50)}
}

STATUS_MESSAGES = {
    "pending": "Product is in the planning phase",
    "in_progress": "Product is currently being developed",
    "review": "Product is under review and testing",
    "completed": "Product has been completed successfully",
    "on_hold": "Product is temporarily on hold"
}


@app.get("/")
async def root():
    return {
        "message": "Dummy Product Status API",
        "endpoints": {
            "GET /health": "Health check endpoint",
            "POST /product-status": "Get product status by order request",
            "GET /product-status/{order_id}": "Get product status by order ID"
        }
    }


@app.get("/health")
async def health():
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}


@app.post("/product-status", response_model=ProductStatus)
async def get_product_status_by_order(order_request: OrderRequest):
    """
    Get product status based on order request.
    Returns a dummy product status with randomized data.
    """
    order_id = order_request.order_id
    product_name = order_request.product_name or f"Product-{order_id}"
    
    # Generate a deterministic status based on order_id hash for consistency
    # But with some randomization for variety
    status_key = random.choice(list(PRODUCT_STATUSES.keys()))
    
    # Make it somewhat deterministic based on order_id
    if len(order_id) > 0:
        hash_val = hash(order_id) % 5
        status_list = list(PRODUCT_STATUSES.keys())
        status_key = status_list[hash_val % len(status_list)]
    
    status_info = PRODUCT_STATUSES[status_key]
    
    # Generate progress percentage based on status
    progress_range = status_info["progress_range"]
    progress_percentage = random.randint(progress_range[0], progress_range[1])
    
    # Generate estimated completion date (random days from now)
    days_ahead = random.randint(1, 90)
    if status_key == "completed":
        days_ahead = -random.randint(1, 30)  # Completed in the past
    
    estimated_completion = (datetime.now() + timedelta(days=days_ahead)).isoformat()
    
    return ProductStatus(
        order_id=order_id,
        product_name=product_name,
        status=status_key,
        progress_percentage=progress_percentage,
        current_phase=status_info["phase"],
        estimated_completion=estimated_completion,
        last_updated=datetime.now().isoformat(),
        message=STATUS_MESSAGES[status_key]
    )


@app.get("/product-status/{order_id}", response_model=ProductStatus)
async def get_product_status_by_id(order_id: str, product_name: Optional[str] = None):
    """
    Get product status by order ID (alternative GET endpoint).
    """
    order_request = OrderRequest(order_id=order_id, product_name=product_name)
    return await get_product_status_by_order(order_request)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

