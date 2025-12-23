from uuid import UUID

from fastapi.testclient import TestClient

from app.main import app
from app.models import models

# add FactoryBoy

def _post(order_id: str, payload):
    url = app.url_path_for("order_add_goods", order_id=order_id)
    with TestClient(app) as client:
        return client.post(url, json=payload)

def test_add_to_order_success(db):
    order_id = "feedface-0000-0000-0000-000000000001"
    prod_id_existent = "deadbeef-0000-0000-0000-000000000001"
    prod_id_new = "deadbeef-0000-0000-0000-000000000005"
    payload = [{"id": prod_id_existent, "quantity": 3}, {"id": prod_id_new, "quantity": 4}]
    resp = _post(order_id, payload)
    assert resp.status_code == 200
    assert resp.json() == {"message": "ok"}

    # verify quantity increased (was 2 in test data -> 5)
    qi = (
        db.query(models.OrderItem)
        .filter(models.OrderItem.order_id == UUID(order_id), models.OrderItem.product_id == UUID(prod_id_existent))
        .one()
    )
    assert qi.quantity == 5

    qi = (
        db.query(models.OrderItem)
        .filter(models.OrderItem.order_id == UUID(order_id), models.OrderItem.product_id == UUID(prod_id_new))
        .one()
    )
    assert qi.quantity == 4

def test_add_to_order_missing_product_returns_400():
    order_id = "feedface-0000-0000-0000-000000000001"
    payload = [{"id": "00000000-0000-0000-0000-000000000099", "quantity": 1}]
    resp = _post(order_id, payload)
    assert resp.status_code == 400
    data = resp.json()
    assert isinstance(data.get("detail"), list)


def test_add_to_order_insufficient_quantity_returns_400():
    order_id = "feedface-0000-0000-0000-000000000001"
    # product ...0002 has quantity 5 in test data
    payload = [{"id": "deadbeef-0000-0000-0000-000000000002", "quantity": 6}]
    resp = _post(order_id, payload)
    assert resp.status_code == 400


def test_add_to_order_invalid_order_returns_400():
    order_id = "00000000-0000-0000-0000-000000000099"
    payload = [{"id": "deadbeef-0000-0000-0000-000000000001", "quantity": 1}]
    resp = _post(order_id, payload)
    assert resp.status_code == 400


def test_add_to_order_zero_or_negative_quantity_returns_422():
    order_id = "feedface-0000-0000-0000-000000000001"
    for quantity in (0, -1):
        payload = [{"id": "deadbeef-0000-0000-0000-000000000001", "quantity": quantity}]
        resp = _post(order_id, payload)
        assert resp.status_code == 422


def test_duplicate_product_rows_returns_400(db):
    # send two rows with same product;
    order_id = "feedface-0000-0000-0000-000000000002"
    prod_id = "deadbeef-0000-0000-0000-000000000001"
    payload = [{"id": prod_id, "quantity": 2}, {"id": prod_id, "quantity": 3}]

    resp = _post(order_id, payload)
    assert resp.status_code == 400
