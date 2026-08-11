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
- Organization API with creation, listing, retrieval, partial update and deletion endpoints
- Pydantic request and response schemas
- Repository and service layers
- Request-scoped SQLAlchemy sessions
- Duplicate slug handling with HTTP 409
- Pagination with stable ordering
- Dedicated PostgreSQL test database
- Automated API, configuration, database and health-check tests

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
│   └── env.py
├── app/
│   ├── api/
│   │   ├── dependencies.py
│   │   └── v1/
│   │       ├── health.py
│   │       └── organizations.py
│   ├── core/
│   │   └── config.py
│   ├── db/
│   │   ├── base.py
│   │   └── session.py
│   ├── models/
│   │   └── organization.py
│   ├── repositories/
│   │   └── organization.py
│   ├── schemas/
│   │   └── organization.py
│   ├── services/
│   │   └── organization.py
│   └── main.py
├── tests/
│   ├── conftest.py
│   ├── test_config.py
│   ├── test_database.py
│   ├── test_health.py
│   └── test_organizations.py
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
TEST_DATABASE_URL=postgresql+psycopg://taskflow_user:your_password@127.0.0.1:5432/taskflow_test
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

PostgreSQL must be running. Development and testing must use separate databases.

Apply migrations to the test database:

```bash
alembic -x test=true upgrade head
```

Run the complete test suite:

```bash
pytest -v
```

Tests use `taskflow_test` and isolated transactions. Each transaction is rolled back after the test, preventing test data from contaminating the development database.

## Organization API

Available endpoints:

- `POST /api/v1/organizations`
- `GET /api/v1/organizations`
- `GET /api/v1/organizations/{organization_id}`
- `PATCH /api/v1/organizations/{organization_id}`
- `DELETE /api/v1/organizations/{organization_id}`

### Partial update

`PATCH` updates only the fields included in the request.

Example:

```json
{
  "name": "Nexora Digital"
}
```
The omitted `slug` remains unchanged.

A successful partial update returns `200 OK` with the complete updated organization, including `id`, `name`, `slug`, `created_at` and `updated_at`.

It is also possible to update the slug or both fields.

Empty bodies, explicit `null` values, unexpected fields and invalid values return `422`.

A slug already used by another organization returns `409`.

### Delete

`DELETE` performs a physical hard delete of the organization.

Example: `DELETE /api/v1/organizations/{organization_id}`

A successful deletion returns `204 No Content` with an empty response body.

Possible responses include:

- `200 OK` for successful retrieval and partial update
- `201 Created` for successful creation
- `204 No Content` for successful deletion
- `404 Not Found` when a valid organization UUID does not exist
- `409 Conflict` when a slug is already in use
- `422 Unprocessable Entity` for invalid request data

The listing endpoint supports `offset` and `limit`.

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

- Project CRUD operations
- Task CRUD operations
- User authentication and authorization
- Docker support
- Continuous integration and deployment