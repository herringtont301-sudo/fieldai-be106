
# FieldAI — Docker Fundamentals and Verification

Course: BE106 — Unit 4, Lesson 1
Date: December 28, 2026
Environment: Windows, PowerShell, VS Code, WSL 2

## 1. Docker Installation

Command:
    docker --version

Actual output:
    Docker version 29.10.2, build 57d3ebd

Command:
    docker run hello-world

Actual result:
    Hello from Docker!

Both hello-world containers completed with Exited (0).

## 2. Docker vs. Python Virtual Environment

A Python virtual environment isolates Python dependencies.
Docker packages the application, Python runtime, dependencies,
and system libraries into a consistent container environment.

This reduces environment differences when deploying FieldAI.

## 3. Dockerfile

    FROM python:3.14-slim
    WORKDIR /app
    COPY requirements.txt .
    RUN pip install --no-cache-dir -r requirements.txt
    COPY . .
    ENV PORT=8000
    EXPOSE 8000
    CMD ["sh", "-c", "exec gunicorn --bind 0.0.0.0:${PORT:-8000} 'app:create_app(\"production\")'"]

Gunicorn version: 27.0.1

The application factory explicitly loads the production configuration.

## 4. Docker Ignore and Security

The .dockerignore excludes the local virtual environment,
environment files, Git history, Python cache files,
and local database files.

Verification command:

    docker exec fieldai-api python -c "from pathlib import Path; print('.env exists:', Path('/app/.env').exists()); print('.venv exists:', Path('/app/.venv').exists()); print('.git exists:', Path('/app/.git').exists())"

Actual results:

    .env exists: False
    .venv exists: False
    .git exists: False

## 5. Build Verification

Command:

    docker build -t fieldai:1.0 .

Actual results:

    Building 16.9s (11/11) FINISHED
    naming to docker.io/library/fieldai:1.0

Command:

    docker image ls fieldai

Actual results:

    Image: fieldai:1.0
    Image ID: 031eb3207e8d
    Disk usage: 251MB
    Content size: 59.8MB

## 6. Runtime Configuration

Command:

    docker run -d --name fieldai-api -p 127.0.0.1:8000:8000 --env-file .env -e DATABASE_URL=sqlite:///container.db fieldai:1.0

Actual container ID:

    737c844bce88

Reported environment verification results:

    JWT_SECRET present: True
    DATABASE_URL correct: True

Runtime configuration keeps credentials out of the image.
The secret value is intentionally omitted from this report.

## 7. Container and Gunicorn Verification

Command:

    docker ps

Actual results:

    Image: fieldai:1.0
    Status: Up 12 minutes
    Ports: 127.0.0.1:8000->8000/tcp
    Name: fieldai-api

Command:

    docker logs fieldai-api

Actual startup log excerpts:

    [INFO] Starting gunicorn 27.0.1
    [INFO] Listening at: http://0.0.0.0:8000 (1)
    [INFO] Using worker: sync
    [INFO] Booting worker with pid: 7

## 8. HTTP Health Check

Command:

    curl.exe -i http://127.0.0.1:8000/health

Actual response:

    HTTP/1.1 200 OK
    Server: gunicorn
    Content-Type: application/json

    {"status":"ok"}


## 9. Image vs. Container vs. Volume

### Image — fieldai:1.0

A read-only template containing:

- Python 3.14-slim base image
- Installed requirements.txt dependencies
- FieldAI application code
- Required system libraries
- Gunicorn startup command

The image is a frozen recipe for FieldAI.

### Container — fieldai-api

A running instance of the image containing:

- Its own writable layer
- Runtime environment variables
- Gunicorn application processes
- Network configuration for HTTP requests

Removing the container removes its writable layer,
but the original image remains unchanged.

### Volume — Persistent Storage

A volume provides persistent, mutable storage independent
of the container's writable layer.

It allows data, such as inspection records, to survive
container removal and replacement.

The image is a read-only application template,
while the volume stores data that changes during operation.

Persistent volume configuration will be implemented
and verified in a subsequent lesson.


## 10. JWT Statelessness

JWT authentication does not require a server-side session
store because each request supplies a signed token.

Containers can independently validate tokens when they
share compatible signing secrets and validation settings.

The database is still required for users, inspections,
and ownership enforcement.

## 11. Verification Summary

- Docker installation: PASS
- Hello-world execution: PASS
- Image build: PASS
- Container startup: PASS
- Gunicorn startup: PASS
- Runtime environment configuration: PASS
- Sensitive file exclusion checks: PASS
- HTTP health endpoint: PASS

The containerized health endpoint responds successfully.

Database migrations, persistent volume configuration,
and authenticated CRUD testing inside the container
remain to be verified.
