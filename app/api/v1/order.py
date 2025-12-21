from uuid import UUID

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.order import GoodsRows, ResponseOrder
from app.service.order import (
    build_upsert_stmt,
    check_product_availability,
    check_product_unique,
    execute_upsert,
)


router = APIRouter(prefix="/api/v1/orders")

# logger


@router.post("/add_goods/{order_id}", name="order_add_goods", response_model=ResponseOrder)  # auth to prod
def add_to_order(
    order_id: UUID,
    rows: GoodsRows,
    db: Session = Depends(get_db),
):
    # validate
    check_product_unique(rows)
    check_product_availability(db, rows)
    # no reserve stock here
    stmt = build_upsert_stmt(order_id, rows)
    execute_upsert(db, stmt)

    return ResponseOrder(message="ok")
