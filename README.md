# DbBeacon

PostgreSQL monitoring and AI-assisted incident analysis platform.

> Project scaffold created. Development will continue module by module.

## Current status

The FastAPI backend foundation is ready. Database, monitoring, incident analysis,
AI, frontend, and deployment features will be added in later stages.

## Backend setup

Python 3.11 or newer is required.

```bash
cd backend
python -m venv .venv
```

Activate the virtual environment on Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Activate the virtual environment on Unix-like systems:

```bash
source .venv/bin/activate
```

Install the application and development dependencies:

```bash
python -m pip install -e ".[dev]"
```

## Run the backend

From the `backend` directory:

```bash
python -m uvicorn app.main:app --reload
```

## Run tests

From the `backend` directory:

```bash
python -m pytest
```

## Local endpoints

- Health: http://localhost:8000/api/v1/health
- Swagger UI: http://localhost:8000/docs
