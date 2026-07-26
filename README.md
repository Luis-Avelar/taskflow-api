# TaskFlow API

TaskFlow API is a REST API for managing projects and tasks. It is being developed as a professional backend portfolio project using Python, FastAPI and PostgreSQL.

## Current status

The current backend foundation includes:

- FastAPI application
- Versioned API router
- Root endpoint
- Health-check endpoint
- Automatic Swagger documentation
- Centralized environment configuration
- PostgreSQL connection with SQLAlchemy 2.x
- Database migrations with Alembic
- Initial `Organization` domain model
- Automated configuration, database connection and health-check tests

## Technology stack

- Python 3
- FastAPI
- Uvicorn
- PostgreSQL
- SQLAlchemy 2.x
- Psycopg 3
- Alembic
- Pydantic Settings
- Pytest
- HTTPX

## Requirements

- Python 3.13 or compatible
- PostgreSQL 17 or compatible
- Git

## Project structure

```text
taskflow-api/
├── alembic/
│   ├── versions/
│   │   └── 57e49450339c_create_organizations_table.py
│   ├── env.py
│   └── script.py.mako
├── app/
│   ├── api/
│   │   └── v1/
│   │       └── health.py
│   ├── core/
│   │   └── config.py
│   ├── db/
│   │   ├── base.py
│   │   └── session.py
│   ├── models/
│   │   └── organization.py
│   └── main.py
├── tests/
│   ├── test_config.py
│   ├── test_database.py
│   └── test_health.py
├── .env.example
├── .gitignore
├── alembic.ini
├── README.md
└── requirements.txt
```

## Local installation

Clone the repository:

```bash
git clone https://github.com/Luis-Avelar/taskflow-api.git
cd taskflow-api
```

Create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

## PostgreSQL setup

Create a PostgreSQL user and database:

```sql
CREATE ROLE taskflow_user WITH LOGIN;
CREATE DATABASE taskflow_db OWNER taskflow_user;
```

Assign a password securely from the PostgreSQL console:

```text
\password taskflow_user
```

## Environment variables

Copy the environment template:

```bash
cp .env.example .env
```

Update `.env` with your local PostgreSQL password:

```env
APP_NAME=TaskFlow API
APP_VERSION=0.1.0
ENVIRONMENT=development
DATABASE_URL=postgresql+psycopg://taskflow_user:your_password@127.0.0.1:5432/taskflow_db
```

The real `.env` file is ignored by Git and must not be committed.

## Database migrations

Apply all available migrations:

```bash
alembic upgrade head
```

Show the currently applied revision:

```bash
alembic current
```

Create a new migration after changing SQLAlchemy models:

```bash
alembic revision --autogenerate -m "describe database change"
```

## Run the API

```bash
python -m uvicorn app.main:app --reload
```

Local endpoints:

- API root: http://127.0.0.1:8000/
- Health check: http://127.0.0.1:8000/api/v1/health
- Swagger documentation: http://127.0.0.1:8000/docs

## Run automated tests

PostgreSQL must be running and the `.env` configuration must be valid.

```bash
pytest -v
```

The current database test executes only a controlled `SELECT 1` query and does not modify stored information.

## Current domain model

### Organization

The initial organization entity contains:

- UUID primary key
- Required organization name
- Required and unique slug
- Timezone-aware creation timestamp
- Timezone-aware update timestamp
- Database constraints preventing blank names and slugs

## Planned features

- Organization API schemas and CRUD endpoints
- Project CRUD operations
- Task CRUD operations
- Request data validation
- User authentication and authorization
- Dedicated test database
- Docker support
- Continuous integration and deployment