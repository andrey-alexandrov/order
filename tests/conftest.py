from pathlib import Path

import pytest
import sqlalchemy as sa
from sqlalchemy.orm.session import Session

from app.db.session import get_db


@pytest.fixture(autouse=True, scope="function")
def prepare_db(db: Session):
    """Quick and dirty way to setup test db."""
    db.execute(sa.text("TRUNCATE order_items, orders, products, clients, category_ltree CASCADE;"))
    db.commit()
    sql_path = Path(__file__).resolve().parents[1] / "test_data" / "insert_test_data.sql"
    sql = sql_path.read_text()
    rows = sql.split(";")
    for row in rows:
        if row.strip():
            db.execute(sa.text(row))
    db.commit()


db = pytest.fixture()(get_db)

# @pytest.fixture()
# def db():
#     """Provide a SQLAlchemy Session for tests."""
#     session = SessionLocal()
#     try:
#         yield session
#     finally:
#         session.close()
