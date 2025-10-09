from __future__ import annotations

from datetime import date, timedelta
from typing import Optional

from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from .models import Base, Product, Supplier, Purchase, Sale
import os
from sqlalchemy.engine import URL


def seed(database_url: Optional[str] = None) -> None:
    """Create tables and insert realistic sample data.

    If database_url is None, an in-memory SQLite DB is used for quick testing.
    Provide a full DATABASE_URL (e.g. postgres://user:pass@host/db) to seed Postgres.
    """
    # prefer explicit DATABASE_URL env var
    if database_url is None:
        env_db = os.environ.get("DATABASE_URL")
        if env_db:
            database_url = env_db
        else:
            # try building from POSTGRES_* env vars (useful with docker-compose)
            user = os.environ.get("POSTGRES_USER")
            password = os.environ.get("POSTGRES_PASSWORD")
            host = os.environ.get("POSTGRES_HOST", "127.0.0.1")
            port = os.environ.get("POSTGRES_PORT", "5432")
            db = os.environ.get("POSTGRES_DB")
            if user and password and db:
                database_url = str(URL.create(
                    drivername="postgresql+psycopg",
                    username=user,
                    password=password,
                    host=host,
                    port=port,
                    database=db,
                ))
            else:
                database_url = "sqlite+pysqlite:///:memory:"

    engine = create_engine(database_url, echo=False, future=True)

    # create schema
    Base.metadata.create_all(engine)

    today = date.today()

    # realistic sample data
    suppliers = [
        Supplier(name="Taha Trading Co.", city="Tehran", address="خیابان ولیعصر، پلاک 12"),
        Supplier(name="Pars Supplies", city="Isfahan", address="خیابان چهارباغ بالا"),
        Supplier(name="Ariana Importers", city="Shiraz", address="خیابان دلگشا"),
    ]

    products = [
        Product(name="LED Light Bulb 9W", category="Electronics", description="Energy-saving LED bulb, 9W, 220V"),
        Product(name="Ceramic Tile 30x30", category="Building", description="Porcelain ceramic tile, matte finish"),
        Product(name="Stainless Screw M4", category="Hardware", description="Stainless steel machine screw, M4 x 16mm"),
    ]

    # purchases: multiple purchases per product from different suppliers at different costs
    purchases: list[Purchase] = []

    # Product 1 purchases
    purchases.extend([
        Purchase(product=products[0], supplier=suppliers[0], purchase_date=today - timedelta(days=90), quantity=500, unit_cost=0.9),
        Purchase(product=products[0], supplier=suppliers[2], purchase_date=today - timedelta(days=45), quantity=300, unit_cost=1.05),
        Purchase(product=products[0], supplier=suppliers[0], purchase_date=today - timedelta(days=10), quantity=200, unit_cost=1.0),
    ])

    # Product 2 purchases
    purchases.extend([
        Purchase(product=products[1], supplier=suppliers[1], purchase_date=today - timedelta(days=120), quantity=1000, unit_cost=4.5),
        Purchase(product=products[1], supplier=suppliers[1], purchase_date=today - timedelta(days=30), quantity=400, unit_cost=4.8),
    ])

    # Product 3 purchases
    purchases.extend([
        Purchase(product=products[2], supplier=suppliers[2], purchase_date=today - timedelta(days=200), quantity=2000, unit_cost=0.05),
        Purchase(product=products[2], supplier=suppliers[0], purchase_date=today - timedelta(days=20), quantity=1500, unit_cost=0.06),
    ])

    # Sales: multiple sales for each product with varying prices
    sales: list[Sale] = []

    # Product 1 sales
    sales.extend([
        Sale(product=products[0], sale_date=today - timedelta(days=80), quantity=120, unit_price=2.5),
        Sale(product=products[0], sale_date=today - timedelta(days=40), quantity=200, unit_price=2.2),
        Sale(product=products[0], sale_date=today - timedelta(days=5), quantity=180, unit_price=2.3),
    ])

    # Product 2 sales
    sales.extend([
        Sale(product=products[1], sale_date=today - timedelta(days=100), quantity=300, unit_price=8.0),
        Sale(product=products[1], sale_date=today - timedelta(days=20), quantity=150, unit_price=7.5),
    ])

    # Product 3 sales
    sales.extend([
        Sale(product=products[2], sale_date=today - timedelta(days=180), quantity=500, unit_price=0.2),
        Sale(product=products[2], sale_date=today - timedelta(days=10), quantity=700, unit_price=0.18),
    ])

    # persist all
    with Session(engine) as session:
        session.add_all(suppliers)
        session.add_all(products)
        session.commit()  # commit so products/suppliers get IDs before purchases/sales

        # attach product_id/supplier_id via relationships
        session.add_all(purchases)
        session.add_all(sales)

        session.commit()

    print(f"Seeded database at {database_url}")


if __name__ == "__main__":
    import os

    db_url = os.environ.get("DATABASE_URL")
    seed(db_url)
