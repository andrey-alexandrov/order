from uuid import UUID

from app.schemas.order import GoodsRow
from app.service.order import check_product_availability


def test_check_product_availability_ok(db):
    """Example test with no TestClient, just func."""
    rows = [
        GoodsRow(id=UUID("deadbeef-0000-0000-0000-000000000001"), quantity=1),
        GoodsRow(id=UUID("deadbeef-0000-0000-0000-000000000003"), quantity=2),
    ]
    # no exception
    assert check_product_availability(db, rows) is None
