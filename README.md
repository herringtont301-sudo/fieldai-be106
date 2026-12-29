# AI’IPE — BE106

**Intelligence. Precision. Evidence.**

## Project Overview

AI’IPE (pronounced AI-ip-ee), formerly FieldAI, is an AI-powered
inspection platform being developed to streamline property inspections,
damage documentation, and insurance claims workflows.

The platform is designed to improve accuracy, reduce manual data entry,
and support faster inspection reporting.

## Development Progress

- Flask application factory
- Environment-based configuration
- Secure password hashing
- JWT authentication
- Role-based access control
- Inspector-owned inspection records
- Database models and migrations
- Protected CRUD endpoints
- Docker containerization
- Gunicorn production server
- Verified health endpoint

## Setup

Use Python 3.14 and PowerShell to clone the project, create a virtual
environment, and install the dependencies.

```powershell
git clone https://github.com/herringtont301-sudo/fieldai-be106.git
Set-Location .\fieldai-be106
py -3.14 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

After creating your `.env`, start the development server:

```powershell
python -m flask --app "app:create_app('development')" run
```

## Environment Variables

From the project folder, create a local `.env` from the example:

```powershell
if (-not (Test-Path -LiteralPath .\.env)) {
    Copy-Item -LiteralPath .\.env.example -Destination .\.env
}
```

- `DATABASE_URL` sets the database connection. Use `sqlite:///dev.db`
  for local development or set your own database URI.
  Testing and production require this variable.
- `JWT_SECRET` sets the JWT signing secret. Run the following command
  and use the generated value in your local `.env`.

```powershell
python -c "import secrets; print(secrets.token_hex(32))"
```

Git ignores `.env`. The tracked `.env.example` lists the variables
and their placeholder values.

## Migrations

Apply database migrations from the project folder:

```powershell
python -m flask --app "app:create_app('development')" db upgrade
```

## Project History

Originally developed as FieldAI for the BE106 backend capstone.

Rebranding to AI’IPE began on December 29, 2026.

Historical development documentation retains the original FieldAI
name to preserve the accuracy of recorded commands, evidence,
and testing results.