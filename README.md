# FieldAI-BE106

Unit 4: Docker Compose and PostgreSQL deployment verified.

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

## Docker Compose with PostgreSQL

The application can run as a two-service Docker Compose stack
without modifying the Python application factory.

### Prerequisites

- Git
- Docker Desktop with Docker Compose
- Python 3.14
- PowerShell 7

### Clone the repository

```powershell
git clone https://github.com/herringtont301-sudo/fieldai-be106.git
Set-Location .\fieldai-be106
git switch unit4-docker-deployment
```

### Configure environment variables

For a fresh installation, create a local `.env` from
`.env.example` and generate secure credentials.

```powershell
if (-not (Test-Path -LiteralPath .\.env)) {
    Copy-Item .\.env.example .\.env

    $jwtSecret = py -3.14 -c "import secrets; print(secrets.token_hex(32))"
    $pgPassword = py -3.14 -c "import secrets; print(secrets.token_hex(32))"

    if (($jwtSecret -notmatch '^[0-9a-f]{64}$') -or
        ($pgPassword -notmatch '^[0-9a-f]{64}$')) {
        throw "Secret generation failed."
    }

    (Get-Content .\.env) `
        -replace '^JWT_SECRET=.*$', "JWT_SECRET=$jwtSecret" `
        -replace '^POSTGRES_PASSWORD=.*$', "POSTGRES_PASSWORD=$pgPassword" |
        Set-Content .\.env

    Remove-Variable jwtSecret, pgPassword
}
```

Do not overwrite existing credentials when using an existing
database volume.

The `.env` file is ignored by Git and must not be committed.

Local development can continue using SQLite. Docker Compose
overrides DATABASE_URL to connect the application to PostgreSQL.

### Start the application

Validate the Compose configuration:

```powershell
docker compose config --quiet
```

Build and start both services:

```powershell
docker compose up --build -d --wait --wait-timeout 120
```

Verify the services:

```powershell
docker compose ps
```

### Apply database migrations

```powershell
docker compose exec -T web python -m flask --app "app:create_app('production')" db upgrade
```

Verify the migration revision:

```powershell
docker compose exec -T web python -m flask --app "app:create_app('production')" db current
```

Verify PostgreSQL tables:

```powershell
docker compose exec -T db psql -U inspection_app -d inspections_db -c "\dt"
```

Expected tables:

- alembic_version
- users
- inspections

### Verify the health endpoint

```powershell
curl.exe --max-time 10 -i http://127.0.0.1:8000/health
```

Expected: HTTP 200 OK.

### Verify authentication

Create a synthetic test account:

```powershell
$base = "http://127.0.0.1:8000"
$username = "compose_" + (Get-Date -Format "yyyyMMddHHmmss")
$password = "Test-" + [guid]::NewGuid().ToString("N")

$body = @{
    username = $username
    password = $password
} | ConvertTo-Json

$registered = Invoke-RestMethod -Method Post -Uri "$base/api/auth/register" -ContentType "application/json" -Body $body -TimeoutSec 10 -StatusCodeVariable registerStatus

Write-Host "Registration status: $registerStatus"
```

Expected: 201 Created.

Log in and capture the JWT:

```powershell
$login = Invoke-RestMethod -Method Post -Uri "$base/api/auth/login" -ContentType "application/json" -Body $body -TimeoutSec 10 -StatusCodeVariable loginStatus

$token = $login.access_token

Write-Host "Login status: $loginStatus"
Write-Host "Token received: $([bool]$token)"
```

Expected: 200 OK and Token received: True.

Verify the protected profile:

```powershell
curl.exe --max-time 10 -i -H "Authorization: Bearer $token" "$base/api/auth/profile"
```

### Verify inspection CRUD

Create a synthetic inspection:

```powershell
$headers = @{
    Authorization = "Bearer $token"
}

$inspectionBody = @{
    claim_number = "COMPOSE-TEST-001"
    property_address = "123 Example Street"
    inspection_date = Get-Date -Format "yyyy-MM-dd"
} | ConvertTo-Json

$inspection = Invoke-RestMethod -Method Post -Uri "$base/api/inspections" -Headers $headers -ContentType "application/json" -Body $inspectionBody -TimeoutSec 10 -StatusCodeVariable createStatus

Write-Host "Create status: $createStatus"

$inspectionId = $inspection.id
```

Expected: 201 Created.

Read the inspection:

```powershell
curl.exe --max-time 10 -i -H "Authorization: Bearer $token" "$base/api/inspections/$inspectionId"
```

Update the property address:

```powershell
$updateBody = @{
    property_address = "456 Example Street"
} | ConvertTo-Json

$updated = Invoke-RestMethod -Method Patch -Uri "$base/api/inspections/$inspectionId" -Headers $headers -ContentType "application/json" -Body $updateBody -TimeoutSec 10 -StatusCodeVariable updateStatus

Write-Host "Update status: $updateStatus"
```

Verify the updated record:

```powershell
curl.exe --max-time 10 -i -H "Authorization: Bearer $token" "$base/api/inspections/$inspectionId"
```

Verify that authentication is required:

```powershell
curl.exe --max-time 10 -i "$base/api/inspections"
```

Expected: 401 Unauthorized.

### Verify database persistence

Record the current database container ID:

```powershell
$oldDbContainer = docker compose ps -q db
```

Remove and recreate the containers:

```powershell
docker compose down
docker compose up -d --wait --wait-timeout 120
```

Verify the database container was replaced:

```powershell
$newDbContainer = docker compose ps -q db

Write-Host "Container recreated: $($oldDbContainer -ne $newDbContainer)"
```

Retrieve the original inspection:

```powershell
curl.exe --max-time 10 -i -H "Authorization: Bearer $token" "$base/api/inspections/$inspectionId"
```

Expected: HTTP 200 OK with the original inspection ID
and updated property address.

If the JWT has expired, log in again and refresh the token.

Delete the synthetic inspection:

```powershell
curl.exe --max-time 10 -i -X DELETE -H "Authorization: Bearer $token" "$base/api/inspections/$inspectionId"
```

Expected: 204 No Content.

Verify deletion:

```powershell
curl.exe --max-time 10 -i -H "Authorization: Bearer $token" "$base/api/inspections/$inspectionId"
```

Expected: 404 Not Found.

### Stop the services

```powershell
docker compose down
```

The named PostgreSQL volume preserves database records
when the containers are removed.

Do not use `docker compose down -v` unless permanent
deletion of the database volume is intended.