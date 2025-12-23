from typing import List
from uuid import UUID

from fastapi import HTTPException
from sqlalchemy import Insert, Integer, column, or_, select, values
from sqlalchemy.dialects.postgresql import UUID as UUID_PG, insert
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.models import OrderItem, Product
from app.schemas.order import GoodsRows


def check_product_unique(rows: GoodsRows) -> None:
    if len(rows) != len({row.id for row in rows}):
        raise HTTPException(status_code=400, detail="Duplicate product IDs in request")


def check_product_availability(db: Session, rows: GoodsRows) -> None:
    """Return rows where requested quantity > available or product missing."""
    values_expr = values(column("id", UUID_PG), column("quantity", Integer), name="req_products").data(
        [(row.id, row.quantity) for row in rows]
    )
    stmt = (
        select(
            values_expr.c.id,
            values_expr.c.quantity,
            Product.quantity.label("available_quantity"),
        )
        .join(Product, Product.id == values_expr.c.id, isouter=True)
        .where(or_(values_expr.c.quantity > Product.quantity, Product.quantity.is_(None)))
    )
    response = db.execute(stmt).all()
    if response:
        raise HTTPException(
            status_code=400,
            detail=[
                {
                    "product_id": str(row.id),
                    "requested_quantity": row.quantity,
                    "available_quantity": row.available_quantity,
                }
                for row in response
            ],
        )
    return


def build_upsert_stmt(order_id: UUID, rows: List) -> Insert:
    """INSERT ... ON CONFLICT DO UPDATE."""
    values_expr = values(
        column("order_id", UUID_PG),
        column("product_id", UUID_PG),
        column("quantity", Integer),
        name="insert_products",
    ).data([(order_id, row.id, row.quantity) for row in rows])

    ins_stmt = insert(OrderItem).from_select(
        ["order_id", "product_id", "quantity"],
        select(values_expr.c.order_id, values_expr.c.product_id, values_expr.c.quantity),
    )

    on_conflict_stmt = ins_stmt.on_conflict_do_update(
        index_elements=["order_id", "product_id"],
        set_={"quantity": OrderItem.quantity + ins_stmt.excluded.quantity},
    )
    return on_conflict_stmt


def execute_upsert(db: Session, stmt) -> None:
    try:
        db.execute(stmt)
        db.commit()
    except IntegrityError:
        raise HTTPException(status_code=400, detail="placeholder")
