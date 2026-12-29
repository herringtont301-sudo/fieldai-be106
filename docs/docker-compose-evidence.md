# FieldAI / AI’IPE — Docker Compose and PostgreSQL Evidence

Date: December 29, 2026

Course: BE106 — Unit 4, Lesson 2

Branch: unit4-docker-deployment

## 1. Objective

Deploy the existing Flask application and a PostgreSQL database
using Docker Compose without changing the Python application
factory, models, authentication, or route implementations.

The application is being rebranded as AI’IPE on a separate
development branch.

## 2. PostgreSQL Dependency

Installation command:

```powershell
python -m pip install --timeout 15 --retries 2 "psycopg[binary]"
```

Verification:

```powershell
python -c "import psycopg; print(psycopg.__version__)"
python -m pip check
```

Actual results:

```text
3.3.11
No broken requirements found.
```

Added to requirements.txt:

```text
psycopg[binary]==3.3.11
```

Existing dependencies were preserved.

## 3. Compose Configuration

Created docker-compose.yml with two services:

- web: Flask application using the existing Dockerfile and Gunicorn.
- db: PostgreSQL 17.
- postgres_data: Named persistent database volume.

The application connects to PostgreSQL through the internal
Compose network using the database service name, db.

PostgreSQL readiness is checked using pg_isready.
The web service waits until the database service is healthy.

Validation commands:

```powershell
docker compose config --quiet
docker compose config --services
docker compose config --volumes
```

Actual results:

```text
Configuration validation: No errors

Services:
db
web

Volume:
postgres_data
```

## 4. Build and Startup

```powershell
docker compose up --build -d --wait --wait-timeout 120
```

Actual results:

- PostgreSQL image pulled in 9.9 seconds.
- Application image built in 15.3 seconds.
- Compose network created.
- Persistent database volume created.
- Database container reported healthy.
- Application container started successfully.

Verification command:

```powershell
docker compose ps
```

Verified services:

| Service | Image | Status |
|---------|-------|--------|
| db | postgres:17 | Running and healthy |
| web | fieldai-be106-web | Running |

The application is accessible on 127.0.0.1:8000.
PostgreSQL port 5432 is not published to the host.

## 5. Health Endpoint

```powershell
curl.exe --max-time 10 -i http://127.0.0.1:8000/health
```

Actual response:

```text
HTTP/1.1 200 OK
Server: gunicorn
```

```json
{"status":"ok"}
```

## 6. Database Migrations

Applied existing migrations:

```powershell
docker compose exec -T web python -m flask --app "app:create_app('production')" db upgrade
```

Verified the migration revision:

```powershell
docker compose exec -T web python -m flask --app "app:create_app('production')" db current
```

Actual output:

```text
INFO  [alembic.runtime.migration] Context impl PostgresqlImpl.
INFO  [alembic.runtime.migration] Will assume transactional DDL.
da8aa27cfe77 (head)
```

Verified database tables:

```powershell
docker compose exec -T db psql -U inspection_app -d inspections_db -c "\dt"
```

Actual results:

| Schema | Table | Owner |
|--------|-------|-------|
| public | alembic_version | inspection_app |
| public | inspections | inspection_app |
| public | users | inspection_app |

Three tables were present.

## 7. Authentication Verification

Used a synthetic test account:

```text
User ID: 1
Username: compose_20261229151424
```

Executed the registration and login commands documented
in README.md.

Actual results:

```text
Registration status: 201
Login status: 200
Token received: True
```

Verified the protected profile:

```powershell
curl.exe --max-time 10 -i -H "Authorization: Bearer $token" "$base/api/auth/profile"
```

Actual response:

```text
HTTP/1.1 200 OK
```

```json
{"id":1,"username":"compose_20261229151424"}
```

Verified authentication enforcement:

```powershell
curl.exe --max-time 10 -i "$base/api/inspections"
```

Actual response:

```text
HTTP/1.1 401 UNAUTHORIZED
WWW-Authenticate: Bearer
```

```json
{"code":"UNAUTHORIZED","message":"valid bearer token required"}
```

## 8. Inspection CRUD Verification

Executed the CRUD commands documented in README.md.

### Create

Actual result:

```text
Create status: 201
```

Created inspection:

```text
ID: 1
User ID: 1
Claim number: COMPOSE-TEST-001
Property address: 123 Example Street
Inspection date: 2026-12-29
Status: scheduled
```

### Read

```powershell
curl.exe --max-time 10 -i -H "Authorization: Bearer $token" "$base/api/inspections"
```

Actual result:

```text
HTTP/1.1 200 OK
```

The response contained inspection ID 1, user ID 1,
and a total of one inspection.

### Update

Updated property_address to 456 Example Street.

Actual result:

```text
Update status: 200
```

Retrieved the inspection again and confirmed the updated address.

## 9. Database Persistence

Recorded the original PostgreSQL container ID:

```text
4d4c43bec6bb43a3f2689c4533bf27b2780b1be83217b128b295f09a48233a2e
```

Recreated both Compose containers:

```powershell
docker compose down
docker compose up -d --wait --wait-timeout 120
```

Replacement PostgreSQL container ID:

```text
5675a57d33ead9c52a33fee1b986d23946dc1c6361bba552dcfe951c4d9e9cfd
```

Actual verification:

```text
Container recreated: True
```

Retrieved the inspection after container replacement:

```powershell
curl.exe --max-time 10 -i -H "Authorization: Bearer $token" "$base/api/inspections/$inspectionId"
```

Actual response:

```text
HTTP/1.1 200 OK
```

```json
{"claim_number":"COMPOSE-TEST-001","created_at":"2026-12-29T21:16:29.532357","id":1,"inspection_date":"2026-12-29","property_address":"456 Example Street","status":"scheduled","user_id":1}
```

The inspection ID, ownership, creation timestamp, and updated
address were preserved after the original database container
was replaced.

This demonstrates persistent storage using the named volume.

## 10. Delete Verification

```powershell
curl.exe --max-time 10 -i -X DELETE -H "Authorization: Bearer $token" "$base/api/inspections/$inspectionId"
```

Actual response:

```text
HTTP/1.1 204 NO CONTENT
```

Verified deletion:

```powershell
curl.exe --max-time 10 -i -H "Authorization: Bearer $token" "$base/api/inspections/$inspectionId"
```

Actual response:

```text
HTTP/1.1 404 NOT FOUND
```

```json
{"code":"NOT_FOUND","message":"Inspection not found"}
```

## 11. Security and Configuration

Verified that .env is ignored by Git:

```powershell
git check-ignore .env
```

Actual output:

```text
.env
```

Verified that .env is not tracked:

```powershell
git ls-files -- .env
```

Actual result: No output.

No passwords or JWT tokens are included in this evidence.

## 12. README Verification

Updated README.md with instructions for:

- Cloning the repository.
- Creating .env from .env.example.
- Generating secure credentials.
- Starting Docker Compose.
- Applying database migrations.
- Testing health, authentication, and CRUD.
- Verifying persistent storage.
- Safely stopping the services.

## 13. Conclusion

The Flask application and PostgreSQL database were successfully
deployed together using Docker Compose.

Existing migrations, authentication, CRUD operations, and
persistent database storage were verified.

No Python application code changes were required.

The original AI’IPE rebranding branch was preserved separately.