from sqlalchemy import (
    TIMESTAMP,
    BigInteger,
    CheckConstraint,
    Column,
    ForeignKey,
    Integer,
    String,
    func,
    text,
)
from sqlalchemy.dialects.postgresql import UUID as UUID_PG
from sqlalchemy_utils import LtreeType  # CREATE EXTENSION IF NOT EXISTS ltree;
from sqlalchemy.orm import DeclarativeBase



class Base(DeclarativeBase):
    pass


class BaseModelNoUUID:

    updated_at = Column(TIMESTAMP, server_default=func.now(), onupdate=func.current_timestamp())
    created_at = Column(TIMESTAMP, server_default=func.now())


class BaseModelUUID(BaseModelNoUUID):

    id = Column(
        UUID_PG(as_uuid=True),
        primary_key=True,
        server_default=text("gen_random_uuid()"),
    )


class Product(Base, BaseModelUUID):
    __tablename__ = "products"

    name = Column(String(256), nullable=False)
    # looks quantity should be complex entity with separate table
    quantity = Column(Integer, CheckConstraint("quantity >= 0"), nullable=False, default=0)
    # same for price_cents, history, discounts, platforms, etc.
    price_cents = Column(BigInteger, CheckConstraint("price_cents >= 0"), nullable=False, default=0)
    category_id = Column(
        UUID_PG,
        ForeignKey("category_ltree.id"),
        nullable=True,
    )


class CategoryLTree(Base, BaseModelUUID):
    __tablename__ = "category_ltree"

    tree_id = Column(Integer, nullable=False, unique=True, index=True)
    name = Column(String(256), nullable=False)
    path = Column(LtreeType, nullable=False)


class Client(Base, BaseModelUUID):
    __tablename__ = "clients"

    name = Column(String(256), nullable=False)
    address = Column(String(512), nullable=True)
    # email, phone, etc.
    # manager, type of client, etc.


class Order(Base, BaseModelUUID):
    __tablename__ = "orders"

    date = Column(TIMESTAMP, server_default=func.now(), nullable=False)
    client_id = Column(
        UUID_PG,
        ForeignKey("clients.id"),
        nullable=False,
    )
    # status


class OrderItem(Base, BaseModelNoUUID):
    __tablename__ = "order_items"

    order_id = Column(UUID_PG, ForeignKey("orders.id"), nullable=False, primary_key=True)
    product_id = Column(UUID_PG, ForeignKey("products.id"), nullable=False, primary_key=True)
    quantity = Column(Integer, CheckConstraint("quantity >= 0"), nullable=False, default=1)
    # mb final price

    # relationships
