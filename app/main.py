from fastapi import FastAPI

from app.api.v1.misc import router as misc_router
from app.api.v1.order import router as order_router


app = FastAPI(title="Order Service")

app.include_router(misc_router)
app.include_router(order_router)
