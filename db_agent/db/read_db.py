from __future__ import annotations

import os
import sys
from typing import Optional

from sqlalchemy import create_engine, func, select, text
from sqlalchemy.engine import URL
from sqlalchemy.orm import Session

# Ensure package import
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from db.models import Product, Purchase, Sale, Supplier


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
        return str(URL.create(drivername="postgresql+psycopg", username=user, password=pw, host=host, port=port, database=db))

    # fallback to dev_test.db created by scripts/validate_seed.py
    fallback = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "scripts", "..", "dev_test.db"))
    if os.path.exists(fallback):
        return f"sqlite+pysqlite:///{fallback}"

    # last fallback: in-memory (no data)
    return "sqlite+pysqlite:///:memory:"


def main() -> None:
    url = build_url()
    engine = create_engine(url, future=True)

    print(f"Connecting to: {url}")

    with Session(engine) as session:
        # list products
        products = session.execute(select(Product)).scalars().all()
        if not products:
            print("No products found in database.")
            return

        for p in products:
            # total purchased quantity and avg unit_cost
            purchased = session.execute(
                select(func.coalesce(func.sum(Purchase.quantity), 0), func.coalesce(func.avg(Purchase.unit_cost), 0.0)).where(Purchase.product_id == p.id)
            ).one()

            sold = session.execute(
                select(func.coalesce(func.sum(Sale.quantity), 0), func.coalesce(func.avg(Sale.unit_price), 0.0)).where(Sale.product_id == p.id)
            ).one()

            total_purchased_qty, avg_cost = purchased[0], purchased[1]
            total_sold_qty, avg_price = sold[0], sold[1]
            stock = total_purchased_qty - total_sold_qty

            print(f"Product: {p.name} (id={p.id})")
            print(f"  Category: {p.category}")
            print(f"  Description: {p.description}")
            print(f"  Total purchased: {total_purchased_qty:,} units; Avg purchase cost: {avg_cost:.4f}")
            print(f"  Total sold:      {total_sold_qty:,} units; Avg sale price:    {avg_price:.4f}")
            print(f"  Estimated stock: {stock:,} units")

            # recent purchases
            recent_p = session.execute(
                select(Purchase).where(Purchase.product_id == p.id).order_by(Purchase.purchase_date.desc()).limit(3)
            ).scalars().all()
            if recent_p:
                print("  Recent purchases:")
                for rp in recent_p:
                    sup = session.get(Supplier, rp.supplier_id)
                    print(f"    - {rp.purchase_date}: qty={rp.quantity} unit_cost={rp.unit_cost} from {sup.name if sup else rp.supplier_id}")

            recent_s = session.execute(
                select(Sale).where(Sale.product_id == p.id).order_by(Sale.sale_date.desc()).limit(3)
            ).scalars().all()
            if recent_s:
                print("  Recent sales:")
                for rs in recent_s:
                    print(f"    - {rs.sale_date}: qty={rs.quantity} unit_price={rs.unit_price}")

            print()


if __name__ == "__main__":
    main()
