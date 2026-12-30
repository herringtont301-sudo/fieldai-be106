# AI’IPE — Fresh Clone and Ownership Verification

Intelligence. Precision. Evidence.

## 1. Project Information

- Course: BE106 — Unit 4
- Date: December 30, 2026
- Developer: Tanya Michelle Herrington
- Project: AI’IPE (formerly FieldAI)
- Branch: unit4-docker-deployment
- Verification commit: 1a391cc
- Release tag: v1.0
- Release commit: 08ce5df
- Repository: https://github.com/herringtont301-sudo/fieldai-be106
- Live API: https://aiipe-api.onrender.com/health

## 2. Lesson Objective

Demonstrate that another developer can clone the repository,
follow the README, configure an independent environment,
start the containerized application, and verify that resource
ownership protections remain effective.

All testing used synthetic data in an independent local
PostgreSQL database.

## 3. Fresh Repository Clone

Commands:

```powershell
Set-Location "$HOME\Desktop"

git clone https://github.com/herringtont301-sudo/fieldai-be106.git aiipe-verification

Set-Location .\aiipe-verification

pwd
```

Actual clone output:

```text
Cloning into 'aiipe-verification'...
remote: Enumerating objects: 133, done.
remote: Counting objects: 100% (133/133), done.
remote: Compressing objects: 100% (87/87), done.
Receiving objects: 100% (133/133), 35.37 KiB | 862.00 KiB/s, done.
Resolving deltas: 100% (65/65), done.
```

Verified working directory:

```text
C:\Users\Owner\Desktop\aiipe-verification
```

Result: PASS.

The original development directory was not required.

## 4. Git Branch and Release Verification

Commands:

```powershell
git switch unit4-docker-deployment
git status
git log -1 --oneline
git tag --list
```

Actual results:

```text
On branch unit4-docker-deployment
Your branch is up to date with 'origin/unit4-docker-deployment'.

nothing to commit, working tree clean
```

```text
1a391cc Document v1.0 Render deployment and Neon cloud verification
```

```text
v1.0
```

Result: PASS.

The verification branch includes the v1.0 application and
the subsequent cloud deployment documentation commit.

## 5. Clean Environment Verification

Commands:

```powershell
Test-Path .\.env
Test-Path .\.venv
Test-Path .\docker-compose.yml
Test-Path .\README.md
```

Actual results:

| File or directory | Exists |
|---|---|
| .env | False |
| .venv | False |
| docker-compose.yml | True |
| README.md | True |

Result: PASS.

The fresh repository did not contain local credentials
or a copied virtual environment.

The terminal still displayed the previously activated
virtual environment, but the application itself was
executed inside Docker.

## 6. Independent Environment Configuration

The README instructions were used to create a new .env
from .env.example and generate independent JWT and
PostgreSQL credentials.

Verification commands:

```powershell
Test-Path .\.env
git check-ignore .env
docker compose config --quiet
docker compose config --services
docker compose config --volumes
```

Actual results:

```text
True
.env
```

Compose services:

```text
db
web
```

Compose volume:

```text
postgres_data
```

Result: PASS.

Compose configuration validation completed without errors.
The .env file was correctly excluded from Git.

Passwords, database credentials, and raw JWTs are not
included in this evidence document.

## 7. Troubleshooting Docker Desktop

Initial command:

```powershell
docker ps
```

Observed error:

```text
failed to connect to the docker API at
npipe:////./pipe/dockerDesktopLinuxEngine

The system cannot find the file specified.
```

Cause:

The Docker Desktop Linux engine was not available.

Corrective action:

Start Docker Desktop and wait for the engine to initialize.

Verification command:

```powershell
docker version
```

Actual results:

- Docker Engine Client: 29.10.2
- Docker Desktop Server: 4.103.0
- Docker Engine Server: 29.10.2
- Context: desktop-linux
- Client architecture: windows/amd64
- Server architecture: linux/amd64

Result: PASS.

The Docker connection was restored without modifying
application code.

## 8. Docker Compose Build and Startup

Commands:

```powershell
docker compose up --build -d --wait --wait-timeout 120

docker compose ps
```

Actual build results:

```text
Image aiipe-verification-web            Built
Network aiipe-verification_default      Created
Volume aiipe-verification_postgres_data Created
Container aiipe-verification-db-1       Healthy
Container aiipe-verification-web-1      Healthy
```

Running services:

| Container | Image | Status |
|---|---|---|
| aiipe-verification-db-1 | postgres:17 | Healthy |
| aiipe-verification-web-1 | aiipe-verification-web | Running |

Application port:

```text
127.0.0.1:8000 -> 8000/tcp
```

Result: PASS.

Docker reused cached dependency layers but created a new
network, database volume, and application containers.

The verification application used an independent local
PostgreSQL database rather than the original development
database or the production Neon database.

## 9. Database Migration Verification

Command:

```powershell
docker compose exec -T web python -m flask --app "app:create_app('production')" db upgrade
```

Actual output:

```text
Context impl PostgresqlImpl.
Will assume transactional DDL.

Running upgrade -> 59eb2c193ebb, Create users table
Running upgrade 59eb2c193ebb -> 81aa6075a0ec, Add role to users
Running upgrade 81aa6075a0ec -> da8aa27cfe77, Create inspections table
```

Verify migration revision:

```powershell
docker compose exec -T web python -m flask --app "app:create_app('production')" db current
```

Actual result:

```text
da8aa27cfe77 (head)
```

Verify database tables:

```powershell
docker compose exec -T db psql -U inspection_app -d inspections_db -c "\dt"
```

Actual tables:

| Schema | Table | Owner |
|---|---|---|
| public | alembic_version | inspection_app |
| public | inspections | inspection_app |
| public | users | inspection_app |

Result: PASS.

All required database tables were reproduced using
version-controlled migration files.

## 10. Health Endpoint Verification

Command:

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

Result: PASS.

The application was accessible through its HTTP endpoint.

## 11. Independent User Authentication

Two synthetic inspector accounts were created for
ownership verification.

Setup:

```powershell
$base = "http://127.0.0.1:8000"
$stamp = Get-Date -Format "yyyyMMddHHmmss"

$bodyA = @{
    username = "fresh_inspector_A_$stamp"
    password = "Test-" + [guid]::NewGuid().ToString("N")
} | ConvertTo-Json

$bodyB = @{
    username = "fresh_inspector_B_$stamp"
    password = "Test-" + [guid]::NewGuid().ToString("N")
} | ConvertTo-Json
```

Registration commands:

```powershell
$userA = Invoke-RestMethod -Method Post -Uri "$base/api/auth/register" -ContentType "application/json" -Body $bodyA -StatusCodeVariable statusA

$userB = Invoke-RestMethod -Method Post -Uri "$base/api/auth/register" -ContentType "application/json" -Body $bodyB -StatusCodeVariable statusB
```

Login commands:

```powershell
$loginA = Invoke-RestMethod -Method Post -Uri "$base/api/auth/login" -ContentType "application/json" -Body $bodyA -StatusCodeVariable loginStatusA

$loginB = Invoke-RestMethod -Method Post -Uri "$base/api/auth/login" -ContentType "application/json" -Body $bodyB -StatusCodeVariable loginStatusB

$tokenA = $loginA.access_token
$tokenB = $loginB.access_token
```

Actual login results:

```text
User A login: 200
User A token received: True

User B login: 200
User B token received: True
```

Result: PASS.

Both inspectors successfully authenticated and obtained
JWT access tokens.

The original registration status output was not included
in the retained transcript.

## 12. Inspection Creation

User A created a synthetic inspection.

Commands:

```powershell
$inspectionBody = @{
    claim_number = "FRESH-CLONE-001"
    property_address = "123 Verification Lane"
    inspection_date = Get-Date -Format "yyyy-MM-dd"
} | ConvertTo-Json

$headersA = @{
    Authorization = "Bearer $tokenA"
}

$inspection = Invoke-RestMethod -Method Post -Uri "$base/api/inspections" -Headers $headersA -ContentType "application/json" -Body $inspectionBody -StatusCodeVariable createStatus

$inspectionId = $inspection.id
```

The successful creation was independently verified
through the subsequent owner GET request.

Inspection details:

| Field | Value |
|---|---|
| Inspection ID | 1 |
| Claim number | FRESH-CLONE-001 |
| Property address | 123 Verification Lane |
| Inspection date | 2026-12-30 |
| Status | scheduled |
| Owner ID | 1 |

Result: PASS.

The original POST status output was not included in the
retained transcript.

## 13. Owner Read Verification

Command:

```powershell
curl.exe --max-time 10 -i -H "Authorization: Bearer $tokenA" "$base/api/inspections/$inspectionId"
```

Actual response:

```text
HTTP/1.1 200 OK
```

```json
{
  "claim_number": "FRESH-CLONE-001",
  "created_at": "2026-12-30T18:27:05.837022",
  "id": 1,
  "inspection_date": "2026-12-30",
  "property_address": "123 Verification Lane",
  "status": "scheduled",
  "user_id": 1
}
```

Result: PASS.

The authenticated owner could retrieve their inspection.

## 14. Unauthorized Read Attempt

User B attempted to retrieve User A's inspection.

Command:

```powershell
curl.exe --max-time 10 -i -H "Authorization: Bearer $tokenB" "$base/api/inspections/$inspectionId"
```

Actual response:

```text
HTTP/1.1 403 FORBIDDEN
```

```json
{"code":"FORBIDDEN","message":"Access denied"}
```

Result: PASS.

The authenticated non-owner was denied access.
No inspection details were returned.

## 15. Unauthorized Modification Attempt

User B attempted to modify the property address.

Commands:

```powershell
$attackBody = @{
    property_address = "Unauthorized Modification"
} | ConvertTo-Json

$attackBody | curl.exe --max-time 10 -i -X PATCH -H "Authorization: Bearer $tokenB" -H "Content-Type: application/json" --data-binary "@-" "$base/api/inspections/$inspectionId"
```

Actual response:

```text
HTTP/1.1 403 FORBIDDEN
```

```json
{"code":"FORBIDDEN","message":"Access denied"}
```

Result: PASS.

The unauthorized modification was rejected.

## 16. Unauthorized Deletion Attempt

Command:

```powershell
curl.exe --max-time 10 -i -X DELETE -H "Authorization: Bearer $tokenB" "$base/api/inspections/$inspectionId"
```

Actual response:

```text
HTTP/1.1 403 FORBIDDEN
```

```json
{"code":"FORBIDDEN","message":"Access denied"}
```

Result: PASS.

The unauthorized deletion was rejected.

## 17. Record Integrity Verification

User A retrieved the inspection following all
unauthorized attempts.

Command:

```powershell
curl.exe --max-time 10 -i -H "Authorization: Bearer $tokenA" "$base/api/inspections/$inspectionId"
```

Actual response:

```text
HTTP/1.1 200 OK
```

```json
{
  "claim_number": "FRESH-CLONE-001",
  "created_at": "2026-12-30T18:27:05.837022",
  "id": 1,
  "inspection_date": "2026-12-30",
  "property_address": "123 Verification Lane",
  "status": "scheduled",
  "user_id": 1
}
```

Result: PASS.

The inspection remained accessible to its owner,
and all returned fields matched the original record.

No unauthorized modification or deletion occurred.

## 18. Verification Summary

| Test | Expected | Actual | Result |
|---|---|---|---|
| Fresh clone | Successful | Successful | PASS |
| Clean environment | No existing local credentials | Confirmed | PASS |
| Docker configuration | Valid | Valid | PASS |
| Compose startup | Running services | Running services | PASS |
| PostgreSQL migrations | Current head | da8aa27cfe77 | PASS |
| Health endpoint | 200 | 200 | PASS |
| User A login | 200 | 200 | PASS |
| User B login | 200 | 200 | PASS |
| Inspection creation | Record exists | Verified by GET | PASS |
| Owner read | 200 | 200 | PASS |
| Non-owner read | 403 | 403 | PASS |
| Non-owner update | 403 | 403 | PASS |
| Non-owner delete | 403 | 403 | PASS |
| Record integrity | Unchanged | Unchanged | PASS |

## 19. Engineering Concepts Demonstrated

### Reproducibility

Another developer can reproduce the application using
the GitHub repository and README.

### Environment Isolation

Independent credentials, Docker containers, networks,
and database volumes prevent dependence on the original
development environment.

### Database Migrations

Version-controlled migrations reproduce the database
schema without copying the original database.

### Authentication

JWT authentication verifies the identity of a caller.

### Authorization

An authenticated caller must also have permission to
access the requested resource.

### Resource Ownership

The inspection's user_id must match the authenticated
user's ID before protected resource operations proceed.

### Broken Object Level Authorization

BOLA occurs when a caller gains unauthorized access to
an object by manipulating its identifier.

Previously corrected in commit:

```text
7b8e719 Enforce inspection ownership and remediate BOLA vulnerability
```

### Regression Testing

Repeating previously successful security tests in a
fresh environment verifies that deployment and
configuration changes have not broken existing behavior.

### Record Integrity

Rejecting an unauthorized operation must also leave
the protected record unchanged.

## 20. Conclusion

The BE106 Unit 4 fresh-clone challenge was completed
successfully on December 30, 2026.

AI’IPE was independently reproduced using its GitHub
repository and documented README instructions.

The fresh clone confirms that AI’IPE enforces resource
ownership by rejecting unauthorized read, update, and
delete requests with 403 Forbidden while preserving
the owner's inspection record unchanged.

No Python application code changes were required.

Maestro confirmed successful completion of the
reproducibility and ownership verification objectives.