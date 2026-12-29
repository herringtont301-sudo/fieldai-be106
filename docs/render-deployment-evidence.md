# AI’IPE — Render and Neon Deployment Evidence

Date: December 29, 2026

Course: BE106 — Unit 4, Lesson 3

Branch: unit4-docker-deployment

## 1. Versioned Release

Release: v1.0

Commit: 08ce5df

Commands:

```powershell
git status
git tag v1.0
git push origin v1.0
```

Actual results:

```text
Your branch is up to date with 'origin/unit4-docker-deployment'.
nothing to commit, working tree clean

* [new tag] v1.0 -> v1.0
```

The tagged commit contains the verified Flask backend,
Docker Compose configuration, and PostgreSQL integration.

## 2. Production Architecture

The application was deployed using Render and Neon.

| Component | Configuration |
|-----------|---------------|
| Application host | Render |
| Database host | Neon |
| Runtime | Docker |
| Application server | Gunicorn 27.0.1 |
| Region | Ohio, USA |
| PostgreSQL version | 18 |
| Neon project | aiipe-production |
| Database | neondb |
| Deployment branch | unit4-docker-deployment |
| Application port | 10000 |
| Health check | /health |
| Public URL | https://aiipe-api.onrender.com |

## 3. Production Environment Variables

Production credentials were configured independently in Render.

```text
DATABASE_URL=postgresql+psycopg://neondb_owner:****@ep-lively-dew-bnsfmq28.c-10.us-east-2.aws.neon.tech/neondb?sslmode=require
JWT_SECRET=****
PORT=10000
```

The database URL above is redacted and shows the essential
connection parameters.

The local .env file was not uploaded or shared with Render.
A separate production JWT secret was generated.

## 4. Troubleshooting and Database Preparation

During pre-deployment database validation, the initial
connection failed the application's target verification.

Actual error:

```text
AssertionError
Original environment restored.
Database target verification failed.
```

I inspected the hostname, database, driver, and SSL mode
without displaying credentials.

Actual diagnostic result:

```text
Host: ep-lively-dew-bnsfmq28-pooler.c-10.us-east-2.aws.neon.tech
Database: neondb
Driver: postgresql+psycopg
SSL mode: require
```

Cause:

The connection string contained a pooled hostname rather
than the direct hostname required by my migration procedure.

Resolution:

I obtained the direct connection string from Neon and
repeated the target verification and migration commands.

Actual result:

```text
Neon production database target verified
Context impl PostgresqlImpl.
Running upgrade -> 59eb2c193ebb, Create users table
Running upgrade 59eb2c193ebb -> 81aa6075a0ec, Add role to users
Running upgrade 81aa6075a0ec -> da8aa27cfe77, Create inspections table
da8aa27cfe77 (head)
Original environment restored.
```

The Neon connector independently confirmed the presence of:

- alembic_version
- inspections
- users

The recorded migration revision was da8aa27cfe77.

## 5. Render Deployment Logs

The first Render deployment succeeded.

Actual log excerpts:

```text
[2026-12-29 22:47:11 +0000] [1] [INFO] Starting gunicorn 27.0.1
[2026-12-29 22:47:11 +0000] [1] [INFO] Listening at: http://0.0.0.0:10000 (1)
[2026-12-29 22:47:11 +0000] [1] [INFO] Using worker: sync
[2026-12-29 22:47:11 +0000] [7] [INFO] Booting worker with pid: 7

==> Your service is live
==> Available at your primary URL https://aiipe-api.onrender.com
```

These logs confirm that Gunicorn started, bound to the
expected port, initialized its worker, and passed deployment.

No Render deployment failure occurred.

If a deployment failed, I would compare its HTTP response
with the corresponding Render logs and check the port,
environment variables, startup configuration, and database
connection before making a targeted correction.
# AI’IPE — Render and Neon Deployment Evidence

Date: December 29, 2026

Course: BE106 — Unit 4, Lesson 3

Branch: unit4-docker-deployment

## 1. Versioned Release

Release: v1.0

Commit: 08ce5df

Commands:

```powershell
git status
git tag v1.0
git push origin v1.0
```

Actual results:

```text
Your branch is up to date with 'origin/unit4-docker-deployment'.
nothing to commit, working tree clean

* [new tag] v1.0 -> v1.0
```

The tagged commit contains the verified Flask backend,
Docker Compose configuration, and PostgreSQL integration.

## 2. Production Architecture

The application was deployed using Render and Neon.

| Component | Configuration |
|-----------|---------------|
| Application host | Render |
| Database host | Neon |
| Runtime | Docker |
| Application server | Gunicorn 27.0.1 |
| Region | Ohio, USA |
| PostgreSQL version | 18 |
| Neon project | aiipe-production |
| Database | neondb |
| Deployment branch | unit4-docker-deployment |
| Application port | 10000 |
| Health check | /health |
| Public URL | https://aiipe-api.onrender.com |

## 3. Production Environment Variables

Production credentials were configured independently in Render.

```text
DATABASE_URL=postgresql+psycopg://neondb_owner:****@ep-lively-dew-bnsfmq28.c-10.us-east-2.aws.neon.tech/neondb?sslmode=require
JWT_SECRET=****
PORT=10000
```

The database URL above is redacted and shows the essential
connection parameters.

The local .env file was not uploaded or shared with Render.
A separate production JWT secret was generated.

## 4. Troubleshooting and Database Preparation

During pre-deployment database validation, the initial
connection failed the application's target verification.

Actual error:

```text
AssertionError
Original environment restored.
Database target verification failed.
```

I inspected the hostname, database, driver, and SSL mode
without displaying credentials.

Actual diagnostic result:

```text
Host: ep-lively-dew-bnsfmq28-pooler.c-10.us-east-2.aws.neon.tech
Database: neondb
Driver: postgresql+psycopg
SSL mode: require
```

Cause:

The connection string contained a pooled hostname rather
than the direct hostname required by my migration procedure.

Resolution:

I obtained the direct connection string from Neon and
repeated the target verification and migration commands.

Actual result:

```text
Neon production database target verified
Context impl PostgresqlImpl.
Running upgrade -> 59eb2c193ebb, Create users table
Running upgrade 59eb2c193ebb -> 81aa6075a0ec, Add role to users
Running upgrade 81aa6075a0ec -> da8aa27cfe77, Create inspections table
da8aa27cfe77 (head)
Original environment restored.
```

The Neon connector independently confirmed the presence of:

- alembic_version
- inspections
- users

The recorded migration revision was da8aa27cfe77.

## 5. Render Deployment Logs

The first Render deployment succeeded.

Actual log excerpts:

```text
[2026-12-29 22:47:11 +0000] [1] [INFO] Starting gunicorn 27.0.1
[2026-12-29 22:47:11 +0000] [1] [INFO] Listening at: http://0.0.0.0:10000 (1)
[2026-12-29 22:47:11 +0000] [1] [INFO] Using worker: sync
[2026-12-29 22:47:11 +0000] [7] [INFO] Booting worker with pid: 7

==> Your service is live
==> Available at your primary URL https://aiipe-api.onrender.com
```

These logs confirm that Gunicorn started, bound to the
expected port, initialized its worker, and passed deployment.

No Render deployment failure occurred.

If a deployment failed, I would compare its HTTP response
with the corresponding Render logs and check the port,
environment variables, startup configuration, and database
connection before making a targeted correction.

## 6. Local and Live Health Verification

Commands:

```powershell
curl.exe --max-time 10 -i http://127.0.0.1:8000/health

curl.exe --max-time 90 -i https://aiipe-api.onrender.com/health
```

Actual local response:

```text
HTTP/1.1 200 OK
Server: gunicorn
{"status":"ok"}
```

Actual live response:

```text
HTTP/1.1 200 OK
x-render-origin-server: gunicorn
{"status":"ok"}
```

## 7. Local and Live Authentication

Setup:

```powershell
$targets = [ordered]@{
    Local = "http://127.0.0.1:8000"
    Live = "https://aiipe-api.onrender.com"
}

$username = "release_test_" + (Get-Date -Format "yyyyMMddHHmmss")
$password = "Test-" + [guid]::NewGuid().ToString("N")

$body = @{
    username = $username
    password = $password
} | ConvertTo-Json

$authByTarget = @{}
```

Authentication commands:

```powershell
foreach ($target in $targets.Keys) {
    $url = $targets[$target]

    $registered = Invoke-RestMethod -Method Post -Uri "$url/api/auth/register" -ContentType "application/json" -Body $body -TimeoutSec 30 -StatusCodeVariable registerStatus -ErrorAction Stop

    Write-Host "Registration status: $registerStatus"
    Write-Host "User ID: $($registered.id)"
    Write-Host "Username: $($registered.username)"

    $login = Invoke-RestMethod -Method Post -Uri "$url/api/auth/login" -ContentType "application/json" -Body $body -TimeoutSec 30 -StatusCodeVariable loginStatus -ErrorAction Stop

    $authByTarget[$target] = $login.access_token

    Write-Host "Login status: $loginStatus"
    Write-Host "Token received: $([bool]$login.access_token)"
}
```

Actual results:

```text
Local:
Registration status: 201
User ID: 2
Username: release_test_20261229171813
Login status: 200
Token received: True

Live:
Registration status: 201
User ID: 1
Username: release_test_20261229171813
Login status: 200
Token received: True
```

## 8. Local and Live Inspection Creation

Commands:

```powershell
$inspectionBody = @{
    claim_number = "RELEASE-TEST-001"
    property_address = "123 Example Street"
    inspection_date = "2026-12-29"
} | ConvertTo-Json

$inspectionByTarget = @{}

foreach ($target in $targets.Keys) {
    $url = $targets[$target]

    $headers = @{
        Authorization = "Bearer $($authByTarget[$target])"
    }

    $inspection = Invoke-RestMethod -Method Post -Uri "$url/api/inspections" -Headers $headers -ContentType "application/json" -Body $inspectionBody -TimeoutSec 30 -StatusCodeVariable createStatus -ErrorAction Stop

    $inspectionByTarget[$target] = $inspection.id

    Write-Host "Create status: $createStatus"

    $inspection | Select-Object id, claim_number, property_address, status, user_id
}
```

Actual local result:

```text
Create status: 201
id: 2
claim_number: RELEASE-TEST-001
property_address: 123 Example Street
status: scheduled
user_id: 2
```

Actual live result:

```text
Create status: 201
id: 1
claim_number: RELEASE-TEST-001
property_address: 123 Example Street
status: scheduled
user_id: 1
```

## 9. Inspection Retrieval

Commands:

```powershell
foreach ($target in $targets.Keys) {
    $url = $targets[$target]
    $inspectionId = $inspectionByTarget[$target]

    curl.exe --max-time 30 -i -H "Authorization: Bearer $($authByTarget[$target])" "$url/api/inspections/$inspectionId"
}
```

Actual local response:

```text
HTTP/1.1 200 OK
```

```json
{"claim_number":"RELEASE-TEST-001","created_at":"2026-12-29T23:19:56.431760","id":2,"inspection_date":"2026-12-29","property_address":"123 Example Street","status":"scheduled","user_id":2}
```

Actual live response:

```text
HTTP/1.1 200 OK
```

```json
{"claim_number":"RELEASE-TEST-001","created_at":"2026-12-29T23:19:56.631415","id":1,"inspection_date":"2026-12-29","property_address":"123 Example Street","status":"scheduled","user_id":1}
```

## 10. Independent Cloud Database Verification

A read-only query was executed through the Neon connector:

```sql
SELECT i.id, i.claim_number, i.property_address,
       i.status, i.user_id, u.username
FROM public.inspections AS i
JOIN public.users AS u ON u.id = i.user_id
WHERE i.id = 1
  AND i.claim_number = 'RELEASE-TEST-001'
  AND u.username = 'release_test_20261229171813';
```

Actual result:

```text
id: 1
claim_number: RELEASE-TEST-001
property_address: 123 Example Street
status: scheduled
user_id: 1
username: release_test_20261229171813
```

One matching record was returned, independently confirming
that the public API successfully stored the inspection in Neon.

## 11. Local Versus Live Results

| Test | Local | Live |
|------|-------|------|
| Health | 200 | 200 |
| Registration | 201 | 201 |
| Login | 200 | 200 |
| JWT received | True | True |
| Create inspection | 201 | 201 |
| Retrieve inspection | 200 | 200 |
| Default status | scheduled | scheduled |

Both environments behave consistently because they use the
same application factory, route implementations, authentication
logic, database models, and migration revision.

Different environment variables allow the application to
connect to separate databases without changing its core logic.

The independently generated record IDs are expected to differ.

## 12. Conclusion

The v1.0 Flask backend was successfully deployed to Render
with an independent Neon PostgreSQL database.

Public HTTPS access, authentication, inspection creation,
retrieval, and cloud database storage were verified.

All inspection and account information used for testing
was synthetic.

The deployed application is a working educational release,
not yet approved for handling real policyholder information.

## 6. Local and Live Health Verification

Commands:

```powershell
curl.exe --max-time 10 -i http://127.0.0.1:8000/health

curl.exe --max-time 90 -i https://aiipe-api.onrender.com/health
```

Actual local response:

```text
HTTP/1.1 200 OK
Server: gunicorn
{"status":"ok"}
```

Actual live response:

```text
HTTP/1.1 200 OK
x-render-origin-server: gunicorn
{"status":"ok"}
```

## 7. Local and Live Authentication

Setup:

```powershell
$targets = [ordered]@{
    Local = "http://127.0.0.1:8000"
    Live = "https://aiipe-api.onrender.com"
}

$username = "release_test_" + (Get-Date -Format "yyyyMMddHHmmss")
$password = "Test-" + [guid]::NewGuid().ToString("N")

$body = @{
    username = $username
    password = $password
} | ConvertTo-Json

$authByTarget = @{}
```

Authentication commands:

```powershell
foreach ($target in $targets.Keys) {
    $url = $targets[$target]

    $registered = Invoke-RestMethod -Method Post -Uri "$url/api/auth/register" -ContentType "application/json" -Body $body -TimeoutSec 30 -StatusCodeVariable registerStatus -ErrorAction Stop

    Write-Host "Registration status: $registerStatus"
    Write-Host "User ID: $($registered.id)"
    Write-Host "Username: $($registered.username)"

    $login = Invoke-RestMethod -Method Post -Uri "$url/api/auth/login" -ContentType "application/json" -Body $body -TimeoutSec 30 -StatusCodeVariable loginStatus -ErrorAction Stop

    $authByTarget[$target] = $login.access_token

    Write-Host "Login status: $loginStatus"
    Write-Host "Token received: $([bool]$login.access_token)"
}
```

Actual results:

```text
Local:
Registration status: 201
User ID: 2
Username: release_test_20261229171813
Login status: 200
Token received: True

Live:
Registration status: 201
User ID: 1
Username: release_test_20261229171813
Login status: 200
Token received: True
```

## 8. Local and Live Inspection Creation

Commands:

```powershell
$inspectionBody = @{
    claim_number = "RELEASE-TEST-001"
    property_address = "123 Example Street"
    inspection_date = "2026-12-29"
} | ConvertTo-Json

$inspectionByTarget = @{}

foreach ($target in $targets.Keys) {
    $url = $targets[$target]

    $headers = @{
        Authorization = "Bearer $($authByTarget[$target])"
    }

    $inspection = Invoke-RestMethod -Method Post -Uri "$url/api/inspections" -Headers $headers -ContentType "application/json" -Body $inspectionBody -TimeoutSec 30 -StatusCodeVariable createStatus -ErrorAction Stop

    $inspectionByTarget[$target] = $inspection.id

    Write-Host "Create status: $createStatus"

    $inspection | Select-Object id, claim_number, property_address, status, user_id
}
```

Actual local result:

```text
Create status: 201
id: 2
claim_number: RELEASE-TEST-001
property_address: 123 Example Street
status: scheduled
user_id: 2
```

Actual live result:

```text
Create status: 201
id: 1
claim_number: RELEASE-TEST-001
property_address: 123 Example Street
status: scheduled
user_id: 1
```

## 9. Inspection Retrieval

Commands:

```powershell
foreach ($target in $targets.Keys) {
    $url = $targets[$target]
    $inspectionId = $inspectionByTarget[$target]

    curl.exe --max-time 30 -i -H "Authorization: Bearer $($authByTarget[$target])" "$url/api/inspections/$inspectionId"
}
```

Actual local response:

```text
HTTP/1.1 200 OK
```

```json
{"claim_number":"RELEASE-TEST-001","created_at":"2026-12-29T23:19:56.431760","id":2,"inspection_date":"2026-12-29","property_address":"123 Example Street","status":"scheduled","user_id":2}
```

Actual live response:

```text
HTTP/1.1 200 OK
```

```json
{"claim_number":"RELEASE-TEST-001","created_at":"2026-12-29T23:19:56.631415","id":1,"inspection_date":"2026-12-29","property_address":"123 Example Street","status":"scheduled","user_id":1}
```

## 10. Independent Cloud Database Verification

A read-only query was executed through the Neon connector:

```sql
SELECT i.id, i.claim_number, i.property_address,
       i.status, i.user_id, u.username
FROM public.inspections AS i
JOIN public.users AS u ON u.id = i.user_id
WHERE i.id = 1
  AND i.claim_number = 'RELEASE-TEST-001'
  AND u.username = 'release_test_20261229171813';
```

Actual result:

```text
id: 1
claim_number: RELEASE-TEST-001
property_address: 123 Example Street
status: scheduled
user_id: 1
username: release_test_20261229171813
```

One matching record was returned, independently confirming
that the public API successfully stored the inspection in Neon.

## 11. Local Versus Live Results

| Test | Local | Live |
|------|-------|------|
| Health | 200 | 200 |
| Registration | 201 | 201 |
| Login | 200 | 200 |
| JWT received | True | True |
| Create inspection | 201 | 201 |
| Retrieve inspection | 200 | 200 |
| Default status | scheduled | scheduled |

Both environments behave consistently because they use the
same application factory, route implementations, authentication
logic, database models, and migration revision.

Different environment variables allow the application to
connect to separate databases without changing its core logic.

The independently generated record IDs are expected to differ.

## 12. Conclusion

The v1.0 Flask backend was successfully deployed to Render
with an independent Neon PostgreSQL database.

Public HTTPS access, authentication, inspection creation,
retrieval, and cloud database storage were verified.

All inspection and account information used for testing
was synthetic.

The deployed application is a working educational release,
not yet approved for handling real policyholder information.