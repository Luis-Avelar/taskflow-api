# TaskFlow API

TaskFlow API is a REST API for managing projects and tasks. It is being developed as a professional backend portfolio project using Python and FastAPI.

## Current status

The initial project foundation is complete:

- FastAPI application
- Root endpoint
- Health-check endpoint
- Automatic Swagger documentation
- Automated health-check test

## Technology stack

- Python 3
- FastAPI
- Uvicorn
- Pytest
- HTTPX

## Project structure

```text
taskflow-api/
├── app/
│   ├── __init__.py
│   ├── main.py
│   └── api/
│       ├── __init__.py
│       └── v1/
│           ├── __init__.py
│           └── health.py
├── tests/
│   ├── __init__.py
│   └── test_health.py
├── .gitignore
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

## Run the API

```bash
python -m uvicorn app.main:app --reload
```

Local endpoints:

- API root: http://127.0.0.1:8000/
- Health check: http://127.0.0.1:8000/api/v1/health
- Swagger documentation: http://127.0.0.1:8000/docs

## Run automated tests

```bash
pytest -v
```

## Planned features

- Project CRUD operations
- Task CRUD operations
- Data validation
- PostgreSQL integration
- Database migrations
- User authentication and authorization
- Docker support
- Continuous integration and deployment
