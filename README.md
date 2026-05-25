# Ocean Nexus

Ocean Nexus is a premium, futuristic web application built with FastAPI, PostgreSQL, Redis, Tailwind CSS, and Docker. The platform delivers glassmorphism UI, real-time notifications, JWT authentication, an admin dashboard, analytics, and production-ready architecture.

## Features

- FastAPI REST API with JWT authentication
- Login, registration, email verification, password reset
- User profiles, role-based admin panel, CRUD operations
- Responsive glassmorphism UI with modern animations
- WebSocket notifications and caching support
- PostgreSQL database with migration support
- Docker Compose deployment with Nginx reverse proxy

## Installation

### Local development

1. Copy the sample environment file:

```bash
cp .env.example .env
```

2. Build and run using Docker Compose:

```bash
docker-compose up --build
```

3. Open the app at `http://localhost`.

### From source

1. Create a Python virtual environment.

```bash
python -m venv venv
venv\Scripts\activate
```

2. Install dependencies.

```bash
pip install -r requirements.txt
```

3. Create a local `.env` from `.env.example` and update credentials.

4. Run the application.

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

## Docker Setup

- `web`: FastAPI app container
- `db`: PostgreSQL database
- `redis`: Redis cache
- `nginx`: Reverse proxy for production-ready deployment

## Project Structure

- `app/`: Python code and application modules
- `templates/`: Jinja2 templates for page rendering
- `app/static/`: Tailwind-inspired styles and JavaScript
- `migrations/`: Alembic migration environment
- `nginx/`: Nginx configuration

## Notes

- Email sending is configured through SMTP and will log content if SMTP is unavailable.
- Use `alembic` for database migrations after updating models.

## Credits

Ocean Nexus is designed as a premium isolated project scaffold for modern web applications.
