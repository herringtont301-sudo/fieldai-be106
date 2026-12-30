# BE106 Final Examination Review Guide

## AI’IPE — Intelligence. Precision. Evidence.

Developer: Tanya Michelle Herrington
Program: AI Software Engineering
Course: BE106
Date: December 30, 2026

Repository:
https://github.com/herringtont301-sudo/fieldai-be106

Live API:
https://aiipe-api.onrender.com/health

Release: v1.0
Release commit: 08ce5df
Fresh-clone evidence commit: 827115d

---

# UNIT 1 — APPLICATION FOUNDATION

## 1. Project Purpose

AI’IPE is a backend API designed to manage property
inspection records and support future AI-assisted
insurance claims workflows.

The current release implements the backend foundation.
Future AI-assisted inspection capabilities are planned,
not yet implemented in v1.0.

## 2. Application Architecture

Technology stack:

- Python 3.14
- Flask
- SQLAlchemy
- Flask-Migrate
- Alembic
- Werkzeug
- PyJWT
- SQLite
- PostgreSQL
- Psycopg
- Gunicorn
- Docker
- Docker Compose
- Git
- GitHub
- Render
- Neon

## 3. Project Structure

| File | Responsibility |
|---|---|
| app/__init__.py | Application factory |
| app/config.py | Environment configuration |
| app/extensions.py | Database and migration extensions |
| app/models.py | Database models |
| app/main.py | Health endpoint |
| app/auth.py | Authentication and authorization |
| app/inspections.py | Inspection CRUD operations |
| app/errors.py | Error handling |
| migrations/ | Version-controlled database migrations |
| requirements.txt | Python dependencies |
| Dockerfile | Container image instructions |
| docker-compose.yml | Multi-container configuration |
| .dockerignore | Build-context exclusions |
| .gitignore | Version-control exclusions |
| .env.example | Environment variable template |
| README.md | Developer setup instructions |
| docs/ | Engineering evidence |

## 4. Application Factory

An application factory is a function that creates
and configures a Flask application.

AI’IPE uses:

```python
create_app(config_name)
```

Supported configuration names:

- development
- testing
- production

Benefits:

- Separates application creation from execution.
- Supports different runtime environments.
- Avoids duplicating application logic.
- Simplifies testing and deployment.
- Supports centralized extension initialization.

Local development:

```powershell
python -m flask --app "app:create_app('development')" run
```

Production:

```bash
gunicorn --bind 0.0.0.0:8000 'app:create_app("production")'
```

The Dockerfile supports an environment-configured PORT.

## 5. Blueprints

Flask blueprints organize related routes into modules.

AI’IPE uses:

- main_bp
- auth_bp
- inspections_bp

Blueprints improve modularity and maintainability.

## 6. Environment Variables

Environment variables separate configuration
and credentials from application code.

Examples:

- DATABASE_URL
- JWT_SECRET
- POSTGRES_DB
- POSTGRES_USER
- POSTGRES_PASSWORD
- PORT

The local .env file is ignored by Git.

The .env.example file is tracked and contains
placeholders rather than production credentials.

Production credentials are configured separately
through Render's environment variables.

---

# UNIT 2 — DATABASES AND SECURITY

## 7. Database Models

AI’IPE has two main application models:

### User

- id
- username
- password_hash
- role
- created_at

### Inspection

- id
- user_id
- claim_number
- property_address
- inspection_date
- status
- created_at

The default inspection status is scheduled.

## 8. Relationships

User and Inspection have a one-to-many relationship.

One user can own multiple inspection records.

Each inspection belongs to one user.

```text
User
  id
   |
   | 1-to-many
   |
Inspection
  user_id
```

Primary key:

Uniquely identifies a database record.

Foreign key:

References a primary key in another table.

In AI’IPE:

```text
inspections.user_id -> users.id
```

Foreign keys support referential integrity.

They do not automatically enforce HTTP authorization.

The application must enforce access permissions.

## 9. ORM

ORM means Object-Relational Mapping.

SQLAlchemy maps Python objects to relational database
tables and translates ORM operations into SQL.

Typical operations:

```python
db.session.add(record)
db.session.commit()
db.session.rollback()
db.session.delete(record)
```

A commit persists a transaction.

A rollback reverses uncommitted transaction changes.

## 10. Database Migrations

A database migration is a version-controlled change
to the database schema.

Migrations allow developers to reproduce the same
schema across different environments.

AI’IPE migration history:

| Revision | Purpose |
|---|---|
| 59eb2c193ebb | Create users table |
| 81aa6075a0ec | Add user role |
| da8aa27cfe77 | Create inspections table |

Current verified migration head:

```text
da8aa27cfe77 (head)
```

Common commands:

```powershell
flask db migrate -m "Describe schema change"
flask db upgrade
flask db current
flask db history
```

These commands require the appropriate Flask application
configuration.

A migration describes a schema change.

An upgrade applies pending migrations.

A downgrade reverses migrations when supported.
Downgrades require caution because they may remove data.

## 11. Authentication vs Authorization

Authentication answers:

Who are you?

Authorization answers:

What are you allowed to do?

Example:

An inspector successfully logs in and receives a JWT.

Authentication succeeded.

The inspector attempts to retrieve another inspector's
inspection.

Authorization fails because the inspector does not own it.

## 12. Password Hashing

Passwords must not be stored in plaintext.

AI’IPE uses Werkzeug password hashing.

The password audit verified the scrypt hash format.

Registration uses:

```python
generate_password_hash(password)
```

Login verification uses:

```python
check_password_hash(stored_hash, password)
```

Hashing is designed to be one-way.

Encryption is reversible using the appropriate key.

Password hashing is intentionally computationally
expensive to make password guessing more difficult.

A salt helps prevent identical passwords from
producing identical stored hashes.

## 13. JWT Authentication

JWT means JSON Web Token.

A JWT commonly consists of:

```text
Header.Payload.Signature
```

The header identifies the token type and algorithm.

The payload contains claims.

The signature protects against unauthorized alteration.

AI’IPE uses HS256 signing.

HS256 uses a shared secret for signing and verification.

JWT claims in the current implementation:

- sub: authenticated user's ID
- role: assigned role
- exp: expiration time

AI’IPE access tokens expire after 30 minutes.

A signed JWT is not necessarily encrypted.

Sensitive information should not be placed in
its payload.

## 14. Bearer Tokens

Protected requests include an Authorization header.

```http
Authorization: Bearer <ACCESS_TOKEN>
```

AI’IPE's jwt_required decorator validates the token
before allowing access to a protected route.

It checks the signature using the configured secret,
restricts the accepted algorithm to HS256, requires
the defined claims, and rejects expired or invalid tokens.

It assigns the authenticated user ID to:

```python
g.user_id
```

Flask's g object holds application-context-local
information, normally scoped to the current request.

## 15. JWT Expiration

The exp claim limits the token's valid lifetime.

Once a token expires, it must no longer be accepted.

An expired token should receive:

```text
401 Unauthorized
```

Expiration reduces the period during which a stolen
token can be used, but it does not immediately revoke
a token that has already been issued.

## 16. Role-Based Access Control

RBAC means Role-Based Access Control.

AI’IPE has:

- inspector
- admin

Regular users cannot access admin-only functionality.

The administrative route checks the current role
stored in the database.

A normal inspector requesting an administrative
endpoint receives 403 Forbidden.

## 17. Broken Object Level Authorization

BOLA occurs when an authenticated caller can access
a resource that belongs to another user.

Example:

User A owns inspection 1.

User B submits a request for inspection 1.

If the API verifies the JWT but fails to check
ownership, User B may gain unauthorized access.

AI’IPE corrected this vulnerability by comparing:

```python
inspection.user_id
```

against:

```python
g.user_id
```

An ownership mismatch returns 403 Forbidden.

Historical remediation commit:

```text
7b8e719 Enforce inspection ownership and remediate BOLA vulnerability
```

Authentication alone does not prevent BOLA.

## 18. Future Security Hardening

Current release improvements planned:

- Login and registration rate limiting.
- JWT issuer and audience validation.
- Additional automated authorization tests.
- Token revocation or session invalidation strategy.
- Least-privilege database credentials.
- Security logging and monitoring.
- Secure handling of future inspection photographs.
- Protection of actual policyholder information.

These are future improvements, not claims of
completed v1.0 features.

---

# UNIT 3 — REST APIs AND CRUD

## 19. REST API

A REST-style API exposes resources through HTTP
methods and resource-oriented URLs.

AI’IPE's primary resource is an inspection.

## 20. CRUD Operations

CRUD means:

- Create
- Read
- Update
- Delete

| Operation | HTTP Method | Successful Status |
|---|---|---|
| Create | POST | 201 |
| Read | GET | 200 |
| Update | PATCH | 200 |
| Delete | DELETE | 204 |

PATCH modifies selected fields.

PUT generally replaces or updates a resource as
a complete representation, according to its API contract.

GET should not modify application resources.

## 21. HTTP Status Codes

| Code | Meaning | AI’IPE Example |
|---|---|---|
| 200 | OK | Successful login or retrieval |
| 201 | Created | Inspection created |
| 204 | No Content | Successful deletion |
| 400 | Bad Request | Invalid field or request body |
| 401 | Unauthorized | Missing, invalid, or expired JWT |
| 403 | Forbidden | Authenticated non-owner |
| 404 | Not Found | Inspection does not exist |
| 409 | Conflict | Duplicate username |
| 500 | Internal Server Error | Unexpected server failure |

Important distinction:

401 means valid authentication is missing.

403 means access is prohibited.

404 means the requested resource was not found,
or its existence is intentionally concealed.

AI’IPE uses 403 for an existing inspection owned
by another user.

## 22. API Endpoint Reference

| Method | Endpoint | Permission |
|---|---|---|
| GET | /health | Public |
| POST | /api/auth/register | Public |
| POST | /api/auth/login | Public |
| GET | /api/auth/profile | Authenticated |
| PATCH | /api/auth/profile | Authenticated |
| GET | /api/auth/admin | Admin |
| POST | /api/inspections | Authenticated |
| GET | /api/inspections | Authenticated, owner-scoped |
| GET | /api/inspections/{id} | Owner |
| PATCH | /api/inspections/{id} | Owner |
| DELETE | /api/inspections/{id} | Owner |

A separate feature branch introduces /api/info
for AI’IPE branding. It is not part of the
original v1.0 release.

## 23. Input Validation

Input validation ensures that submitted data
follows the application's requirements.

Examples:

- Required fields.
- Correct data types.
- Valid string lengths.
- Valid inspection dates.
- Allowed status values.
- Rejection of unauthorized ownership changes.

Ownership must be assigned by the server from
the authenticated identity, rather than trusting
a client-supplied user ID.

## 24. Pagination

Pagination divides large result sets into
smaller responses.

Example:

```text
GET /api/inspections?page=1&per_page=20
```

AI’IPE returns pagination metadata including:

- items
- page
- pages
- per_page
- total

Pagination improves usability and can reduce the
amount of data returned per request.

The query must remain scoped to the authenticated
owner before results are paginated.

## 25. Error Handling

Consistent JSON error responses allow clients
to interpret failures predictably.

Example:

```json
{
  "code": "FORBIDDEN",
  "message": "Access denied"
}
```

Error responses should avoid exposing secrets,
internal stack traces, or unnecessary private data.

---

# UNIT 4 — CONTAINERS AND DEPLOYMENT

## 26. Docker Images and Containers

Docker image:

A packaged, reusable application filesystem
and configuration.

Docker container:

A running or stopped instance created from an image.

Dockerfile:

Instructions used to build an image.

Docker does not require the host machine's existing
Python virtual environment to run the container.

## 27. Dockerfile

AI’IPE's Dockerfile:

```dockerfile
FROM python:3.14-slim

WORKDIR /app

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

COPY . .

ENV PORT=8000

EXPOSE 8000

CMD ["sh", "-c", "exec gunicorn --bind 0.0.0.0:${PORT:-8000} 'app:create_app(\"production\")'"]
```

Explanation:

- FROM selects the base image.
- WORKDIR sets the container working directory.
- COPY transfers required files into the image.
- RUN executes a build-time command.
- ENV sets an environment variable.
- EXPOSE documents the intended listening port.
- CMD specifies the default runtime command.

EXPOSE does not publish a port to the host by itself.

## 28. Docker Build Cache

Docker can reuse layers from previous builds.

Copying requirements.txt before application code
allows dependency installation to remain cached
when only application files change.

Build cache does not mean that a new database
container shares existing database records.

## 29. Docker Ignore

The .dockerignore file excludes unnecessary or
sensitive files from the build context.

Examples:

- .env
- .venv
- .git
- __pycache__
- local database files
- instance/

.gitignore controls Git tracking.

.dockerignore controls Docker build context.

They serve different purposes.

## 30. Gunicorn

Gunicorn is a WSGI application server.

It runs the Flask application in the container
and handles incoming HTTP requests.

The Flask development server is intended for
development rather than production deployment.

Binding to 0.0.0.0 allows the application to
accept connections through container networking.

## 31. Docker Compose

Docker Compose defines and manages multiple
related container services.

AI’IPE uses two services locally:

- web
- db

The web service runs Flask and Gunicorn.

The db service runs PostgreSQL 17.

## 32. Container Networking

Docker Compose provides service-name networking.

The database hostname inside the web container is:

```text
db
```

Example connection shape:

```text
postgresql+psycopg://USER:PASSWORD@db:5432/DBNAME
```

localhost inside the web container refers to
that same container, not the separate db container.

## 33. Port Mapping

AI’IPE uses:

```text
127.0.0.1:8000:8000
```

The host port is 8000.

The container port is 8000.

Binding the published port to 127.0.0.1 limits
access to the local host.

## 34. Health Checks

The PostgreSQL service uses pg_isready to
determine whether the database is accepting connections.

The web service depends on the database becoming healthy.

AI’IPE also exposes an application health endpoint:

```text
GET /health
```

Expected response:

```json
{"status":"ok"}
```

The current /health endpoint confirms that
the application responds to HTTP requests.

It does not independently query the database.

A database readiness check and authenticated
CRUD operations provide additional verification.

## 35. Named Volumes

A named Docker volume preserves data outside
the replaceable container filesystem.

AI’IPE uses:

```text
postgres_data
```

Removing and recreating the PostgreSQL container
does not remove its named volume by default.

Verified persistence commands:

```powershell
docker compose down
docker compose up -d --wait --wait-timeout 120
```

Warning:

```powershell
docker compose down -v
```

removes associated named volumes and can
permanently delete local database records.

## 36. Docker Compose Commands

```powershell
docker compose config --quiet

docker compose up --build -d --wait --wait-timeout 120

docker compose ps

docker compose logs web

docker compose logs db

docker compose down
```

Purpose:

- config validates configuration.
- up builds or starts services.
- -d runs services in the background.
- ps lists service containers.
- logs displays service output.
- down stops and removes project containers.

## 37. Containerized Database Migrations

```powershell
docker compose exec -T web python -m flask --app "app:create_app('production')" db upgrade
```

Verify the current revision:

```powershell
docker compose exec -T web python -m flask --app "app:create_app('production')" db current
```

The commands execute inside the web container.

The application connects to the PostgreSQL service
using its configured DATABASE_URL.

## 38. Local vs Cloud Architecture

Local:

```text
Browser or curl
       |
Docker web container
       |
Docker db container
       |
Named PostgreSQL volume
```

Cloud:

```text
HTTPS client
       |
Render
       |
Docker and Gunicorn
       |
Neon PostgreSQL
```

Local PostgreSQL version: 17.

Cloud Neon PostgreSQL version: 18.

The same application factory and model definitions
are used across both environments.

## 39. Cloud Deployment

Render hosts the application.

Neon hosts the cloud PostgreSQL database.

Gunicorn runs the Flask application.

Production credentials are injected using
Render environment variables.

Render production application port: 10000.

Production database URL shape:

```text
postgresql+psycopg://USER:****@HOST/DBNAME?sslmode=require
```

SSL configuration protects database communication
in transit according to the connection mode.

The local .env file was not uploaded to Render.

## 40. Git Versioning

Git records application history.

GitHub stores the remote repository.

A branch represents an independent development line.

A commit records a particular repository state.

A tag identifies a specific revision.

AI’IPE release:

```text
v1.0 -> 08ce5df
```

Additional documentation commits:

```text
1a391cc Document v1.0 Render deployment and Neon cloud verification

827115d Document fresh-clone reproducibility and resource ownership verification
```

Creating a tag does not automatically deploy
the application.

## 41. Fresh-Clone Reproducibility

The project was cloned into:

```text
C:\Users\Owner\Desktop\aiipe-verification
```

The README was followed to:

1. Clone the repository.
2. Select the deployment branch.
3. Create independent credentials.
4. Build and start Compose.
5. Apply database migrations.
6. Verify the health endpoint.
7. Authenticate two users.
8. Verify resource ownership.
9. Confirm record integrity.

No Python application changes were necessary.

## 42. Fresh-Clone Security Results

| Test | Actual Status |
|---|---|
| Health | 200 |
| User A login | 200 |
| User B login | 200 |
| Owner read | 200 |
| Non-owner read | 403 |
| Non-owner update | 403 |
| Non-owner delete | 403 |
| Owner read after attacks | 200 |

The inspection remained unchanged.

This verified both authorization enforcement
and record integrity.

## 43. Troubleshooting

### Docker Engine Unavailable

Symptom:

Docker Linux engine named pipe not found.

Cause:

Docker Desktop's engine was unavailable.

Fix:

Start Docker Desktop.

Verification:

docker version shows both Client and Server.

### Missing PostgreSQL Environment Variables

Symptom:

Compose configuration reports required variables
missing.

Cause:

The local .env had not been configured with
PostgreSQL credentials.

Fix:

Add the required values to .env.

Verification:

docker compose config --quiet succeeds.

### Neon Database Target Verification

Symptom:

AssertionError during database target validation.

Cause:

A pooled Neon hostname was supplied, while
the migration verification procedure expected
the direct hostname.

Fix:

Use the intended direct connection string
and repeat validation and migrations.

Verification:

da8aa27cfe77 (head)

The first actual Render deployment succeeded.

## 44. Regression Testing

Regression testing repeats previous tests to
confirm that changes have not broken existing behavior.

AI’IPE repeated authentication and ownership tests
after independent container installation.

Security testing verified outcomes rather than
assuming that earlier protection was still working.

---

# FINAL EXAM PRACTICE QUESTIONS

## Question 1

What is the purpose of an application factory?

Answer:

To create and configure application instances
for different environments while reusing the
same application logic.

## Question 2

What is the difference between authentication
and authorization?

Answer:

Authentication verifies identity.
Authorization determines permitted actions.

## Question 3

Why should passwords be hashed instead of stored
in plaintext?

Answer:

Hashing allows password verification without
storing the original password.

## Question 4

Which JWT claim determines expiration?

Answer:

exp.

## Question 5

What does the JWT signature protect against?

Answer:

Unauthorized changes to the signed token contents.

## Question 6

Does a signed JWT automatically encrypt its payload?

Answer:

No.

## Question 7

Which status code should an expired token receive?

Answer:

401 Unauthorized.

## Question 8

Which status code should User B receive when
attempting to modify User A's inspection in AI’IPE?

Answer:

403 Forbidden.

## Question 9

What status code indicates successful deletion
with no response body?

Answer:

204 No Content.

## Question 10

What does BOLA stand for?

Answer:

Broken Object Level Authorization.

## Question 11

How did AI’IPE remediate BOLA?

Answer:

By comparing the resource's user_id with the
authenticated user's g.user_id before allowing
protected resource operations.

## Question 12

What is the relationship between User and Inspection?

Answer:

One-to-many.

## Question 13

What is the difference between a primary key
and a foreign key?

Answer:

A primary key uniquely identifies a record.
A foreign key references a record in another
table or relationship.

## Question 14

Why are migrations committed to Git?

Answer:

To reproduce and track database schema changes
across environments.

## Question 15

What is the difference between a Docker image
and a container?

Answer:

An image is a packaged application template.
A container is an instance created from that
image.

## Question 16

Why does web use db instead of localhost?

Answer:

The db service name resolves to the separate
PostgreSQL container over the Compose network.

localhost refers to the web container itself.

## Question 17

What preserves data after a database container
is recreated?

Answer:

Persistent storage, such as the named PostgreSQL
volume used by AI’IPE.

## Question 18

What happens when docker compose down -v is used?

Answer:

Associated named volumes are removed, potentially
destroying stored database records.

## Question 19

Why should .env be excluded from Git?

Answer:

It can contain confidential credentials and
configuration that should not be exposed.

## Question 20

Why are Render and Neon separate services?

Answer:

Render runs the application.
Neon provides the cloud PostgreSQL database.

## Question 21

What is the purpose of Gunicorn?

Answer:

To serve the WSGI application using a production-
oriented application server.

## Question 22

Does a successful health endpoint prove that
all database operations work?

Answer:

No. Additional database and API integration
tests are required.

## Question 23

What does a Git release tag identify?

Answer:

A specific repository revision associated
with a release.

## Question 24

What is reproducibility?

Answer:

The ability to independently recreate an
application using documented instructions and
version-controlled code.

## Question 25

Why verify the inspection after unauthorized
update and delete attempts?

Answer:

To confirm the rejected requests caused no
unauthorized data changes.

## Question 26

What security improvement should be prioritized
before using public authentication endpoints
with actual customer information?

Answer:

Rate limiting, together with stronger account
security and authentication monitoring, reduces
unrestricted credential guessing.

Other production security requirements must
also be evaluated.

## Question 27

Why did AI’IPE not require route changes when
moving from SQLite to PostgreSQL?

Answer:

SQLAlchemy abstracts supported database
operations, while environment configuration
selects the database connection.

Database-specific behavior still requires testing.

## Question 28

What is the difference between 401, 403, and 404?

Answer:

401: Valid authentication is missing.

403: The requested access is prohibited.

404: The requested resource was not found
or its existence is intentionally concealed.

---

# FINAL PROJECT SUMMARY

AI’IPE demonstrates the implementation of a
containerized REST backend with password hashing,
JWT authentication, role-based authorization,
resource ownership, relational database models,
database migrations, and PostgreSQL persistence.

The application was versioned with Git, deployed
to Render, connected to Neon PostgreSQL, and
verified using local and live HTTP requests.

Fresh-clone testing confirmed that another
developer can reproduce the application using
the README and that ownership protection remains
effective after independent installation.

The v1.0 release is a verified educational backend
foundation for future AI-assisted property
inspection functionality.

It is not yet approved for handling actual
policyholder information.

---

# Supporting Evidence

- [Password Hashing Audit](../app/docs/password-hashing-audit.md)
- [CRUD Challenge](../app/docs/crud-challenge-evidence.md)
- [Docker Fundamentals](docker-fundamentals-evidence.md)
- [Docker Compose](docker-compose-evidence.md)
- [Render Deployment](render-deployment-evidence.md)
- [Fresh Clone Verification](fresh-clone-evidence.md)
- [Developer README](../README.md)

End of BE106 Final Examination Review Guide.