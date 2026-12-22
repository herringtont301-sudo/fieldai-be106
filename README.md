# FieldAI-BE106

Unit 1: Project setup is in progress.

## Setup

Use Python 3.14 and PowerShell to clone the project, create a virtual environment, and install the dependencies.

```powershell
git clone https://github.com/herringtont301-sudo/fieldai-be106.git
Set-Location .\fieldai-be106
py -3.14 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

After creating your `.env` as shown below, start the development server:

```powershell
python -m flask --app "app:create_app('development')" run
```

## Environment variables

From the project folder, create a local `.env` from the example:

```powershell
if (-not (Test-Path -LiteralPath .\.env)) {
    Copy-Item -LiteralPath .\.env.example -Destination .\.env
}
```

- `DATABASE_URL` sets the database connection. Use `sqlite:///dev.db` for local development or set your own database URI. Testing and production require this variable.
- `JWT_SECRET` sets the JWT signing secret. Run `python -c "import secrets; print(secrets.token_hex(32))"` and use the generated value in your local `.env`.

Git ignores `.env`. The tracked `.env.example` lists the variables and their placeholder values.

## Migrations

Flask-Migrate is configured. Once migration files are available, apply them to the development database from the project folder:

```powershell
python -m flask --app "app:create_app('development')" db upgrade
```
