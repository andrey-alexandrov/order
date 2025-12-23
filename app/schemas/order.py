from typing import Annotated
from uuid import UUID

from annotated_types import Len
from pydantic import BaseModel, Field, PositiveInt


class GoodsRow(BaseModel):
    id: UUID = Field(..., description="UUID of the goods item")
    quantity: PositiveInt = Field(..., description="Quantity to add, must be > 0")


GoodsRows = Annotated[list[GoodsRow], Len(min_length=1)]


class ResponseOrder(BaseModel):
    # placeholder
    message: str
