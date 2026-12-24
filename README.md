# LinkLite — Python URL Shortener

A Flask URL shortener with a responsive dashboard, PostgreSQL persistence, Redis caching and Docker Compose.

## Run online or locally with Docker

Requirements: Docker Engine/Desktop and Docker Compose.

```bash
git clone <your-repository-url>
cd python-url-shortener
docker compose up --build -d
```

Open `http://localhost:5000`.

Stop containers (keeps database/cache data):
```bash
docker compose down
```

Stop and delete local database/cache volumes:
```bash
docker compose down -v
```

## Useful checks

```bash
docker compose ps
docker compose logs -f web
curl http://localhost:5000/api/health
```

## Run without Docker (development)

Python 3.12+ is recommended. SQLite is used by default if `DATABASE_URL` is not set.
```bash
python -m venv .venv
source .venv/bin/activate       # Windows: .venv\\Scripts\\activate
pip install -r requirements.txt
python run.py
```

## Project layout

```text
app/
  __init__.py       # Flask app factory, database and Redis setup
  models.py         # URL database model
  routes.py         # Create, redirect and health endpoints
  templates/        # HTML pages
  static/           # CSS
run.py
Dockerfile
compose.yaml
requirements.txt
```

## API

- `GET /` — dashboard
- `POST /shorten` — create a short URL (form)
- `GET /<code>` — redirect and increment click count
- `GET /api/health` — simple service health response

## Notes before production

This is a learning project, not a hardened public URL service. Before exposing it to the internet, add rate limiting, abuse/phishing protections, URL allow/deny policies, CSRF protection, stronger health checks, structured logging, tests, and production secrets. The included Compose passwords are development-only.
