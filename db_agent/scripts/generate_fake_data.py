from __future__ import annotations

import os
import sys
import random
from datetime import date, timedelta
from typing import Optional

from sqlalchemy import create_engine
from sqlalchemy.orm import Session

# ensure package import
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from db.models import Base, Product, Supplier, Purchase, Sale

try:
    from faker import Faker
except Exception as exc:
    raise SystemExit("Faker is required. Install with: pip install Faker") from exc


def build_url() -> str:
    env = os.environ.get("DATABASE_URL")
    if env:
        return env
    user = os.environ.get("POSTGRES_USER")
    pw = os.environ.get("POSTGRES_PASSWORD")
    db = os.environ.get("POSTGRES_DB")
    host = os.environ.get("POSTGRES_HOST", "127.0.0.1")
    port = os.environ.get("POSTGRES_PORT", "5432")
    if user and pw and db:
        from sqlalchemy.engine import URL

        return str(URL.create(drivername="postgresql+psycopg", username=user, password=pw, host=host, port=port, database=db))

    fallback = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "dev_test.db"))
    if os.path.exists(fallback):
        return f"sqlite+pysqlite:///{fallback}"

    return "sqlite+pysqlite:///:memory:"


def generate(n_products: int = 100, n_suppliers: int = 9) -> None:
    fake = Faker()
    url = build_url()
    engine = create_engine(url, future=True)

    with Session(engine) as session:
        Base.metadata.create_all(engine)

        suppliers: list[Supplier] = []
        for _ in range(n_suppliers):
            s = Supplier(name=fake.company(), city=fake.city(), address=fake.address())
            suppliers.append(s)
        session.add_all(suppliers)

        products: list[Product] = []
        categories = ["Electronics", "Building", "Hardware", "Home", "Garden"]
        for _ in range(n_products):
            p = Product(name=fake.word().title() + " " + fake.word().title(), category=random.choice(categories), description=fake.sentence())
            products.append(p)
        session.add_all(products)
        session.commit()

        # purchases and sales
        purchases: list[Purchase] = []
        sales: list[Sale] = []

        for p in products:
            # random number of purchases
            for _ in range(random.randint(2, 5)):
                sup = random.choice(suppliers)
                days_ago = random.randint(5, 365)
                dt = date.today() - timedelta(days=days_ago)
                qty = random.randint(50, 2000)
                unit_cost = round(random.uniform(0.5, 50.0), 2)
                purchases.append(Purchase(product=p, supplier=sup, purchase_date=dt, quantity=qty, unit_cost=unit_cost))

            # random number of sales
            for _ in range(random.randint(2, 6)):
                days_ago = random.randint(1, 365)
                dt = date.today() - timedelta(days=days_ago)
                qty = random.randint(1, 500)
                unit_price = round(random.uniform(0.5, 120.0), 2)
                sales.append(Sale(product=p, sale_date=dt, quantity=qty, unit_price=unit_price))

        session.add_all(purchases)
        session.add_all(sales)
        session.commit()

    print(f"Generated fake data at {url}: {n_products} products, {n_suppliers} suppliers")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("--products", type=int, default=10)
    parser.add_argument("--suppliers", type=int, default=5)
    args = parser.parse_args()
    generate(args.products, args.suppliers)
