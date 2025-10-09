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

Using Ollama (local model image)
--------------------------------

This repository includes a small example script `scripts/use_ollama.py` that demonstrates calling a locally-hosted Ollama model by image SHA using LangChain's `Ollama` wrapper.

Quick steps:

1. Start the Ollama container (db_agent docker-compose has a `ollama` service):

	cd db_agent; docker-compose up -d ollama

2. Ensure the model image with the SHA `sha256:c622a7adec67cf5bd7fe1802b7e26aa583a955a54e91d132889301f50c3e0bd0` is available to Ollama (the `ollama_data` volume maps to `/var/lib/ollama`). If you need to load an image archives into Docker, use `docker load -i image.tar`.

3. Install dependencies and run the script:

	python -m pip install -e .
	pip install langchain ollama requests
	python scripts/use_ollama.py

The script polls `http://localhost:11434/v1/health` to wait for Ollama and then uses LangChain to call the model by providing the SHA as the `model` parameter.

