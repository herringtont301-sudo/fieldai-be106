# AI’IPE — Engineering Project Handbook

## Intelligence. Precision. Evidence.

**Developer:** Tanya Michelle Herrington

**Project:** AI’IPE (formerly FieldAI)

**Organization:** Herrington Solutions LLC

**Development began:** December 2026

**Current release:** v1.0

**Document established:** December 30, 2026

---

## 1. Project Overview

AI’IPE is a property inspection and insurance claims
technology platform designed to support field inspectors
through structured data management, efficient documentation,
and future artificial intelligence capabilities.

The project combines professional catastrophe inspection
experience with software engineering principles.

Its long-term objective is to improve inspection accuracy,
reduce repetitive administrative work, and streamline
property damage documentation.

The current release provides the verified backend
foundation for future development.

---

## 2. Project Resources

| Resource | Location |
|---|---|
| GitHub repository | https://github.com/herringtont301-sudo/fieldai-be106 |
| Live API | https://aiipe-api.onrender.com/health |
| Release tag | v1.0 |
| Release commit | 08ce5df |
| Development branch | unit4-docker-deployment |
| Branding branch | feature/aiipe-rebrand |
| Application hosting | Render |
| Production database | Neon PostgreSQL |
| Neon project name | aiipe-production |

Production credentials are intentionally excluded
from this handbook.

---

## 3. Documentation Directory

This handbook serves as the primary navigation point
for the project's technical documentation.

### Developer Documentation

| Document | Purpose |
|---|---|
| [README](../README.md) | Installation and developer onboarding |
| [BE106 Final Review](be106-final-review.md) | Technical concepts and examination preparation |
| [Password Hashing Audit](../app/docs/password-hashing-audit.md) | Password storage verification |
| [CRUD Challenge](../app/docs/crud-challenge-evidence.md) | Authentication, authorization, and CRUD tests |
| [Docker Fundamentals](docker-fundamentals-evidence.md) | Image and container verification |
| [Docker Compose Evidence](docker-compose-evidence.md) | PostgreSQL integration and persistence |
| [Render Deployment Evidence](render-deployment-evidence.md) | Cloud deployment and production verification |
| [Fresh Clone Evidence](fresh-clone-evidence.md) | Independent installation and security regression testing |

### Branding Documentation

The branding changes are preserved on the
feature/aiipe-rebrand branch.

[AI’IPE Rebrand Evidence](https://github.com/herringtont301-sudo/fieldai-be106/blob/feature/aiipe-rebrand/docs/aiipe-rebrand-evidence.md)

The branding implementation is separate from the
original v1.0 application release.

---

## 4. Technology Stack

| Category | Technology |
|---|---|
| Programming language | Python 3.14 |
| Backend framework | Flask |
| ORM | SQLAlchemy |
| Database migrations | Flask-Migrate and Alembic |
| Password hashing | Werkzeug |
| Authentication | PyJWT |
| Token signing | HS256 |
| Local development database | SQLite |
| Local container database | PostgreSQL 17 |
| Cloud database | Neon PostgreSQL 18 |
| PostgreSQL driver | Psycopg |
| Application server | Gunicorn |
| Containerization | Docker |
| Container orchestration | Docker Compose |
| Version control | Git |
| Repository hosting | GitHub |
| Application hosting | Render |
| Development environment | VS Code |
| Operating system | Windows with WSL2 |
| Terminal | PowerShell |

---

## 5. Application Architecture

### Local Container Architecture

```mermaid
flowchart TD
    A[Client or PowerShell] --> B[Flask and Gunicorn]
    B --> C[Authentication and Authorization]
    C --> D[Inspection CRUD Operations]
    D --> E[SQLAlchemy]
    E --> F[PostgreSQL Container]
    F --> G[Named PostgreSQL Volume]
```

### Cloud Architecture

```mermaid
flowchart TD
    A[HTTPS Client] --> B[Render Web Service]
    B --> C[Docker and Gunicorn]
    C --> D[Flask Application Factory]
    D --> E[Authentication and Ownership Checks]
    E --> F[SQLAlchemy]
    F --> G[Neon PostgreSQL]
```

The same application logic is used across local
and cloud environments.

Environment-specific configuration determines
the database connection and runtime settings.

---

## 6. Application Structure

```text
FieldAI-BE106/
|
|-- app/
|   |-- __init__.py
|   |-- config.py
|   |-- extensions.py
|   |-- models.py
|   |-- main.py
|   |-- auth.py
|   |-- inspections.py
|   |-- errors.py
|   |
|   |-- docs/
|       |-- password-hashing-audit.md
|       |-- crud-challenge-evidence.md
|
|-- docs/
|   |-- project-handbook.md
|   |-- be106-final-review.md
|   |-- docker-fundamentals-evidence.md
|   |-- docker-compose-evidence.md
|   |-- render-deployment-evidence.md
|   |-- fresh-clone-evidence.md
|
|-- migrations/
|-- Dockerfile
|-- docker-compose.yml
|-- requirements.txt
|-- .dockerignore
|-- .gitignore
|-- .env.example
|-- README.md
```

Local-only files, including .env and .venv,
are excluded from the permanent repository.

---

## 7. Database Design

AI’IPE currently contains two primary
application models.

```mermaid
erDiagram
    USER ||--o{ INSPECTION : owns

    USER {
        integer id PK
        string username
        string password_hash
        string role
        datetime created_at
    }

    INSPECTION {
        integer id PK
        integer user_id FK
        string claim_number
        string property_address
        date inspection_date
        string status
        datetime created_at
    }
```

### Relationship

One user can own multiple inspections.

Each inspection belongs to one user.

### Migration History

| Revision | Description |
|---|---|
| 59eb2c193ebb | Create users table |
| 81aa6075a0ec | Add user role |
| da8aa27cfe77 | Create inspections table |

Verified migration head:

```text
da8aa27cfe77 (head)
```

---

## 8. API Reference

| Method | Endpoint | Access |
|---|---|---|
| GET | /health | Public |
| POST | /api/auth/register | Public |
| POST | /api/auth/login | Public |
| GET | /api/auth/profile | Authenticated |
| PATCH | /api/auth/profile | Authenticated |
| GET | /api/auth/admin | Admin |
| POST | /api/inspections | Authenticated |
| GET | /api/inspections | Owner-scoped |
| GET | /api/inspections/{id} | Owner |
| PATCH | /api/inspections/{id} | Owner |
| DELETE | /api/inspections/{id} | Owner |

The /api/info endpoint was introduced separately
on the AI’IPE branding feature branch.

---

## 9. Security Architecture

Implemented protections:

- Password hashing.
- JWT authentication.
- HS256 algorithm restriction during token validation.
- Thirty-minute JWT expiration.
- Role-based authorization.
- Server-assigned inspection ownership.
- Resource ownership verification.
- Input validation.
- Structured JSON error responses.
- Environment-based credential management.
- HTTPS access to the live application.
- SSL-configured production database connection.

### Ownership Security

Inspection access is restricted by comparing
the resource owner with the authenticated user.

A non-owner requesting an existing inspection
receives 403 Forbidden.

### BOLA Remediation

Broken Object Level Authorization was identified
and corrected during development.

Commit:

```text
7b8e719 Enforce inspection ownership and remediate BOLA vulnerability
```

---

## 10. HTTP Status Code Reference

| Status | Meaning |
|---|---|
| 200 | Successful request |
| 201 | Resource created |
| 204 | Successful request without response body |
| 400 | Invalid request |
| 401 | Missing or invalid authentication |
| 403 | Access forbidden |
| 404 | Resource not found |
| 409 | Resource conflict |
| 500 | Unexpected server error |

---

## 11. Frequently Used Commands

### Git

```powershell
git status
git branch --show-current
git log -5 --oneline --decorate
git diff --check
git tag --list
```

### Docker

```powershell
docker version
docker ps
docker ps -a
docker image ls
docker volume ls
```

### Docker Compose

```powershell
docker compose config --quiet
docker compose up --build -d --wait --wait-timeout 120
docker compose ps
docker compose logs web
docker compose logs db
```

### Database Migrations

```powershell
docker compose exec -T web python -m flask --app "app:create_app('production')" db upgrade
```

```powershell
docker compose exec -T web python -m flask --app "app:create_app('production')" db current
```

### Local Health Verification

```powershell
curl.exe --max-time 10 -i http://127.0.0.1:8000/health
```

### Live Health Verification

```powershell
curl.exe --max-time 90 -i https://aiipe-api.onrender.com/health
```

### Stop Local Services

```powershell
docker compose down
```

Do not add the -v option unless intentional
database volume deletion is required.

---

## 12. Verified Application Behavior

### Local and Live Deployment

| Test | Local | Live |
|---|---|---|
| Health | 200 | 200 |
| Registration | 201 | 201 |
| Login | 200 | 200 |
| Inspection creation | 201 | 201 |
| Inspection retrieval | 200 | 200 |

### Fresh Clone Security Verification

| Test | Result |
|---|---|
| Independent repository clone | PASS |
| README reproducibility | PASS |
| Independent environment configuration | PASS |
| Docker Compose startup | PASS |
| Database migration verification | PASS |
| User A authentication | 200 |
| User B authentication | 200 |
| Owner read | 200 |
| Unauthorized read | 403 |
| Unauthorized update | 403 |
| Unauthorized delete | 403 |
| Record integrity | Preserved |

Verification date: December 30, 2026.

---

## 13. Engineering Milestones

| Milestone | Status |
|---|---|
| Flask project foundation | Complete |
| Application factory | Complete |
| Database models | Complete |
| Database migrations | Complete |
| Secure password storage | Complete |
| JWT authentication | Complete |
| Role-based authorization | Complete |
| Inspection CRUD | Complete |
| BOLA remediation | Complete |
| Pagination | Complete |
| Docker containerization | Complete |
| Docker Compose integration | Complete |
| PostgreSQL persistence | Complete |
| Versioned release v1.0 | Complete |
| Render deployment | Complete |
| Neon cloud integration | Complete |
| Fresh-clone verification | Complete |
| Ownership regression testing | Complete |
| Engineering evidence documentation | Complete |
| BE106 final examination | Pending |
| Frontend interface | Planned |
| AI-assisted inspections | Planned |

---

## 14. Significant Git Commits

| Commit | Description |
|---|---|
| 7b8e719 | Enforce inspection ownership and remediate BOLA vulnerability |
| 4c90195 | Containerize FieldAI with Docker and Gunicorn and document verification |
| 08ce5df | Deploy Flask and PostgreSQL with Docker Compose and verify persistence |
| 1a391cc | Document v1.0 Render deployment and Neon cloud verification |
| 827115d | Document fresh-clone reproducibility and resource ownership verification |

Release tag:

```text
v1.0 -> 08ce5df
```

Documentation may continue to evolve without
changing the original release tag.

---

## 15. Development Environment Organization

### Primary Project

```text
C:\Users\Owner\Desktop\FieldAI-BE106
```

Purpose:

- Application development.
- Engineering documentation.
- Version control.
- Feature implementation.

### Verification Project

```text
C:\Users\Owner\Desktop\aiipe-verification
```

Purpose:

- Independent installation.
- Reproducibility testing.
- Security regression testing.
- Developer onboarding verification.

### Production Environment

Render and Neon provide independent cloud
application and database infrastructure.

Development, verification, and production
credentials must remain separate.

---

## 16. Product Roadmap

### Phase 1 — Backend Foundation

Status: Implemented and verified.

- Application architecture.
- Database models.
- Authentication.
- Authorization.
- Inspection management.
- Containerization.
- Cloud deployment.

### Phase 2 — Backend Hardening

Planned:

- Additional automated tests.
- Authentication rate limiting.
- Stronger JWT claim validation.
- Security logging.
- API reference documentation.
- Error monitoring.
- Database privilege review.
- Backup and recovery procedures.

### Phase 3 — User Interface

Planned:

- Login and registration screens.
- Inspector dashboard.
- Inspection creation form.
- Inspection management.
- Search and filtering.
- Responsive mobile-friendly layouts.

### Phase 4 — Inspection Evidence

Planned:

- Secure photograph uploads.
- Inspection photo organization.
- Image metadata management.
- Evidence descriptions.
- Inspector notes.
- Report preparation.
- Appropriate storage and retention policies.

### Phase 5 — Artificial Intelligence

Planned:

- AI-assisted photograph classification.
- Suggested damage descriptions.
- Inspector review and correction.
- Structured information extraction.
- Report drafting assistance.
- Human oversight and evaluation.

AI-generated suggestions must remain subject
to inspector verification.

### Phase 6 — Business Readiness

Planned:

- Domain acquisition.
- Branding integration.
- Trademark and business name review.
- Privacy and security policies.
- Production operating procedures.
- User acceptance testing.
- Commercial release evaluation.

The current educational release must not be
treated as approved for actual policyholder data.

---

## 17. Engineering Definition of Done

A development task is considered complete when:

- The objective is defined.
- Implementation is completed.
- Input validation is checked.
- Security implications are reviewed.
- Expected behavior is tested.
- Relevant regression tests pass.
- Errors and solutions are documented.
- Sensitive information is excluded.
- Changes are committed.
- Changes are pushed to GitHub.
- Supporting documentation is updated.

Verified results must be distinguished from
expected or planned results.

---

## 18. Engineering Journal Template

Use the following template for future lessons,
features, bugs, and infrastructure changes.

```text
Date:

Task:

Objective:

Files Changed:

Implementation:

Engineering Decisions:

Commands Executed:

Observed Errors:

Root Cause:

Corrective Action:

Verification Results:

Security Considerations:

Commit Hash:

Learning Outcomes:

Next Steps:
```

This format preserves both the technical results
and the reasoning behind engineering decisions.

---

## 19. Documentation Maintenance

- Update documentation when application behavior changes.
- Preserve significant historical evidence.
- Use actual test results rather than invented output.
- Clearly identify planned and implemented features.
- Never include production passwords or raw JWTs.
- Keep the README reproducible.
- Update this handbook as new documentation is created.
- Review documentation links before each release.
- Preserve release tags as historical reference points.

Known documentation maintenance items:

- Review duplicated sections in the Render deployment evidence.
- Integrate branding documentation when the rebrand branch
  is merged.
- Create dedicated architecture, API reference, security
  hardening, changelog, and roadmap documents as needed.

---

## 20. Educational and Professional Purpose

AI’IPE originated as a BE106 backend capstone
project in the AI Software Engineering program.

It demonstrates practical experience with:

- Backend software development.
- REST API design.
- Database engineering.
- Authentication and authorization.
- Application security.
- Containerization.
- Cloud deployment.
- Software verification.
- Technical documentation.
- Version control.
- Engineering troubleshooting.

The project is intended to continue evolving beyond
the academic capstone into a professionally developed
software product.

---

## 21. Project Philosophy

Intelligence.

Precision.

Evidence.

AI’IPE combines field inspection experience,
software engineering, and future responsible
AI-assisted workflows.

The application must earn trust through accurate
implementation, secure design, transparent
documentation, and verifiable results.

---

End of AI’IPE Engineering Project Handbook.