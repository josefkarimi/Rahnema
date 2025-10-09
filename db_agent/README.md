DB Agent
========

This small project contains SQLAlchemy models and a seed script to populate a Postgres-compatible schema for Products, Suppliers, Purchases and Sales.

Quick start
-----------

1. Install runtime dependencies (recommended in a venv):

	 pip install "SQLAlchemy>=2.0" "psycopg[binary]>=3.1"

2. Seed a database (Postgres or SQLite):

	 - To seed an in-memory SQLite DB (quick test):

		 python -c "from db.seed import seed; seed()"

	 - To seed a file-based SQLite DB and see counts:

		 python scripts/validate_seed.py

	 - To seed a Postgres DB, set DATABASE_URL and run the script:

		 set DATABASE_URL=postgresql://user:pass@host:port/dbname; python -m db.seed

Files of interest
-----------------

- `db/models.py` - SQLAlchemy ORM models and relationships
- `db/seed.py` - schema creation and sample data insertion
- `scripts/validate_seed.py` - helper that seeds a file SQLite DB and prints table counts

Docker Compose (Postgres)
-------------------------

A `docker-compose.yml` is provided with a Postgres service. To run Postgres locally and seed it:

1. Copy `.env.example` to `.env` and edit credentials if needed.

2. Start Postgres with docker-compose:

	docker compose up -d

3. Seed the Postgres database (the helper reads the same env vars used by docker-compose):

	python scripts/seed_postgres.py

The `scripts/seed_postgres.py` will wait for Postgres to accept connections then run the seed logic.

Generating larger fake datasets
-------------------------------

This project includes a Faker-based generator `scripts/generate_fake_data.py` that populates the schema with realistic fake rows.

Install Faker:

```
pip install Faker
```

Run the generator (uses same DATABASE_URL / POSTGRES_* or falls back to `dev_test.db`):

```
python scripts/generate_fake_data.py --products 20 --suppliers 5
```

