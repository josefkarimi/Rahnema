from __future__ import annotations

import os
import sys
from typing import Optional

from sqlalchemy import create_engine, select, text
from sqlalchemy.engine import URL
from sqlalchemy.orm import Session

# ensure package import
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from db.models import Product, Supplier, Purchase, Sale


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

    fallback = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "dev_test.db"))
    if os.path.exists(fallback):
        return f"sqlite+pysqlite:///{fallback}"

    return "sqlite+pysqlite:///:memory:"


def print_schema_if_exists():
    schema_path = os.path.join(os.path.dirname(PROJECT_ROOT), "schema.sql")
    # the schema file lives in project root
    if os.path.exists(os.path.join(PROJECT_ROOT, "schema.sql")):
        schema_path = os.path.join(PROJECT_ROOT, "schema.sql")
    if os.path.exists(schema_path):
        print("-- schema.sql --")
        with open(schema_path, "r", encoding="utf-8") as f:
            print(f.read())
        print("-- end schema.sql --\n")


def first_row(session: Session, table_model, table_name: str):
    row = session.execute(select(table_model).limit(1)).scalars().first()
    if row is None:
        print(f"{table_name}: <no rows>")
    else:
        print(f"{table_name}: {row}")


def main() -> None:
    print_schema_if_exists()

    url = build_url()
    engine = create_engine(url, future=True)
    print(f"Connecting to: {url}\n")

    with Session(engine) as session:
        first_row(session, Product, "products")
        first_row(session, Supplier, "suppliers")
        first_row(session, Purchase, "purchases")
        first_row(session, Sale, "sales")


if __name__ == "__main__":
    main()
