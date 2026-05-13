# Contacts API (FastAPI + PostgreSQL)

REST API for contact management with authentication, authorization, and email verification.

## Features

- Registration and login with JWT tokens
- Email verification via Mailtrap
- Each user has access only to their own contacts
- Redis cache for the authenticated user lookup
- Password reset flow via email token
- Role-based access for `user` and `admin`
- Admin-only avatar updates
- Avatar upload via Cloudinary
- Rate limiting on /api/users/me route
- CORS enabled
- Docker Compose for PostgreSQL and Redis

## 1. Environment Setup

Copy .env.example to .env and fill in the variables:

# Database

POSTGRES_USER=postgres
POSTGRES_PASSWORD=12345
POSTGRES_DB=contacts_app
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
DB_URL=postgresql+asyncpg://postgres:12345@localhost:5432/contacts_app

# JWT

JWT_SECRET_KEY=your-secret-key
JWT_ALGORITHM=HS256
JWT_EXPIRATION_SECONDS=3600

# Email (Mailtrap Sandbox)

MAIL_USERNAME=mail-name
MAIL_PASSWORD=mail-password
MAIL_FROM=test@example.com
MAIL_SERVER=smtp.meta.ua
MAIL_PORT=465

# Cloudinary

CLOUDINARY_NAME=your-cloud-name
CLOUDINARY_API_KEY=your-api-key
CLOUDINARY_API_SECRET=your-api-secret

# Redis

REDIS_URL=redis://localhost:6379

## 2. Start Services (Docker Compose)

docker-compose up -d db redis

Make sure the database is ready:

docker-compose logs db

# Should show: "database system is ready to accept connections"

## 3. Run Migrations

alembic upgrade head

## 4. Start the Application

poetry run python main.py

Or:

poetry run uvicorn main:app --reload

API is available at: http://127.0.0.1:8000/docs

## API Endpoints

### Auth

POST /api/auth/register - Register a new user
POST /api/auth/login - Login (get JWT token)
GET /api/auth/verify-email/{token} - Verify email
POST /api/auth/request-verify-email - Resend verification email
POST /api/auth/request-password-reset - Send password reset email
POST /api/auth/reset-password/{token} - Complete password reset

### Users

GET /api/users/me - Current user profile (rate limit: 5/min)
PATCH /api/users/avatar - Update avatar (admin only, Cloudinary)

### Contacts (authorization required)

GET /api/contacts/ - List contacts (filters: first_name, last_name, email)
POST /api/contacts/ - Create a contact
GET /api/contacts/{id} - Get contact by ID
PUT /api/contacts/{id} - Full contact replacement
PATCH /api/contacts/{id} - Partial contact update
DELETE /api/contacts/{id} - Delete a contact
GET /api/contacts/birthdays - Birthdays in the next 7 days

## Technologies

- FastAPI - web framework
- SQLAlchemy 2.0 - ORM (async)
- PostgreSQL - database
- Alembic - migrations
- JWT (python-jose) - authorization
- Cloudinary - avatar storage
- Slowapi - rate limiting
- Docker Compose - service orchestration

## Documentation

Sphinx docs are available under `docs/source`.

Build them with:

`sphinx-build -b html docs/source docs/_build/html`

## Testing

Run the test suite with coverage:

`pytest`

The project is configured to enforce at least 75% coverage through `pytest-cov`.
