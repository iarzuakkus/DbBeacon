# DbBeacon

PostgreSQL monitoring and AI-assisted incident analysis platform.

> Project scaffold created. Development will continue module by module.

## Current status

The FastAPI backend, internal PostgreSQL connection, user model, and JWT
authentication foundation are ready. Monitoring, incident analysis, AI,
frontend, and deployment features will be added in later stages.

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
- Database health: http://localhost:8000/api/v1/health/database
- Swagger UI: http://localhost:8000/docs

## Internal PostgreSQL database

This connection is for DbBeacon's own application data. It is separate from the
external PostgreSQL instances that DbBeacon will monitor in later stages.

Create a `.env` file in the project root and define `DATABASE_URL` using the
`postgresql+asyncpg` driver:

```env
DATABASE_URL=postgresql+asyncpg://dbbeacon_user:your_secure_password@localhost:5432/dbbeacon
```

Never commit the real `.env` file to Git. It is already excluded by `.gitignore`.

For local development, a PostgreSQL administrator can create a dedicated user
and database with commands like these:

```sql
CREATE USER dbbeacon_user WITH PASSWORD 'kendi_guvenli_parolan';
CREATE DATABASE dbbeacon OWNER dbbeacon_user;
```

These SQL statements are local development examples. Replace the example
password with your own secure value.

## Alembic

Run Alembic commands from the `backend` directory:

```bash
cd backend
alembic current
alembic history
```

The first business model is `User`. It stores identity and status fields, while
the `hashed_password` column makes the intended storage boundary explicit.
Plain-text passwords are never stored; registration hashes passwords with
Argon2 before persistence.

The initial migration creates the `users` table. Apply it with:

```bash
alembic upgrade head
```

Check migration state with:

```bash
alembic current
alembic history
```

After future model changes, generate a new revision with:

```bash
alembic revision --autogenerate -m "migration description"
```

## Authentication

DbBeacon supports registration, JSON-based login, and access to the current
user profile with a bearer access token. Passwords are hashed with Argon2 and
are never returned by the API or stored as plain text.

Define these settings in the untracked root `.env` file:

```env
JWT_SECRET_KEY=replace_with_your_own_secure_random_value
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

Register a user:

```http
POST /api/v1/auth/register
Content-Type: application/json

{
  "email": "user@example.com",
  "password": "secure-password",
  "full_name": "Example User"
}
```

Log in with a JSON request body:

```http
POST /api/v1/auth/login
Content-Type: application/json

{
  "email": "user@example.com",
  "password": "secure-password"
}
```

The login response contains an access token with a 30-minute default lifetime.
Use it to retrieve the current profile:

```http
GET /api/v1/auth/me
Authorization: Bearer <access-token>
```

The documentation intentionally contains no real JWT secret or token.
