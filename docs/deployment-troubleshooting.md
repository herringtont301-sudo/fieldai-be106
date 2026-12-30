# AI’IPE — Deployment Troubleshooting and Root Cause Analysis

Intelligence. Precision. Evidence.

## 1. Exercise Information

- Developer: Tanya Michelle Herrington
- Course: BE106 — Unit 4
- Date: December 30, 2026
- Exercise: Broken Deployment Challenge
- Practice repository:
  https://github.com/Maestro-College-AI-Software-Engineering/broken-deploy
- Operating system: Windows with WSL2
- Terminal: PowerShell
- Container runtime: Docker Desktop
- Application framework: Flask
- Application server: Gunicorn 23.0.0
- Database: PostgreSQL 16

This exercise was completed using a separate intentionally
broken application supplied by Maestro College.

No AI’IPE application code or production database
configuration was modified.

---

## 2. Learning Objectives

- Diagnose deployment failures using observable evidence.
- Interpret Docker container status and exit codes.
- Analyze application and server logs.
- Distinguish connection failures from HTTP errors.
- Identify incorrect environment configuration.
- Understand container network interfaces.
- Understand Docker Compose service-name networking.
- Apply one targeted correction at a time.
- Verify recovery through repeatable HTTP requests.

---

## 3. Engineering Troubleshooting Methodology

The following methodology was applied throughout
the exercise:

1. Reproduce the failure.
2. Identify the exact symptom.
3. Inspect container status.
4. Review relevant application logs.
5. Identify the likely root cause.
6. Inspect the corresponding configuration.
7. Make one focused correction.
8. Rebuild or recreate the affected services.
9. Verify the result.
10. Document the observed evidence.

Expected behavior was distinguished from actual
observed behavior.

---

## 4. Independent Practice Environment

Commands:

```powershell
Set-Location "$HOME\Desktop"

git clone https://github.com/Maestro-College-AI-Software-Engineering/broken-deploy

Set-Location .\broken-deploy
```

Actual clone output:

```text
Cloning into 'broken-deploy'...
remote: Enumerating objects: 14, done.
remote: Counting objects: 100% (14/14), done.
remote: Compressing objects: 100% (12/12), done.
Receiving objects: 100% (14/14), done.
```

Working directory:

```text
C:\Users\Owner\Desktop\broken-deploy
```

The AI’IPE verification containers were occupying
host port 8000.

The verification stack was stopped before starting
the practice application.

```powershell
docker compose -f "$HOME\Desktop\aiipe-verification\docker-compose.yml" stop
```

This approach avoids port conflicts without deleting
the existing database volume.

---

## 5. Initial Deployment

Command:

```powershell
docker compose up --build
```

Docker successfully:

- Pulled the PostgreSQL 16 image.
- Built the Python 3.12 application image.
- Installed application dependencies.
- Created the Compose network.
- Created the PostgreSQL volume.
- Created the web and database containers.

The PostgreSQL container became healthy.

However, the application container failed to start
successfully.

---

# FAULT 1 — MISSING JWT_SECRET

## 6. Observed Symptom

Command:

```powershell
docker compose ps -a
```

Actual container status:

| Service | Status |
|---|---|
| db | Running and healthy |
| web | Exited (3) |

HTTP verification command:

```powershell
curl.exe --max-time 15 -i http://localhost:8000/health
```

Actual result:

```text
curl: (7) Failed to connect to localhost:8000 after 14 ms: Could not connect to server
```

No HTTP response was received.

---

## 7. Log Investigation

Command:

```powershell
docker compose logs --tail 40 web
```

Relevant error:

```text
File "/app/notes/config.py", line 14, in check

RuntimeError: Missing required environment variable(s): JWT_SECRET
```

Additional logs:

```text
[ERROR] Worker (pid:8) exited with code 3
[ERROR] Shutting down: Master
[ERROR] Reason: Worker failed to boot.
```

---

## 8. Root Cause

The web service did not receive the required
JWT_SECRET environment variable.

The application's startup configuration validation
raised a RuntimeError.

Consequently, Gunicorn could not initialize its
worker, and the web container exited.

This was a startup configuration failure rather
than an HTTP application error.

---

## 9. Corrective Action

File modified:

```text
docker-compose.yml
```

Added the following configuration under the web
service's environment section:

```yaml
JWT_SECRET: "${JWT_SECRET:?required}"
```

A temporary secret was generated in PowerShell:

```powershell
$env:JWT_SECRET = py -3.14 -c "import secrets; print(secrets.token_hex(32))"
```

Verified its presence without displaying the value:

```powershell
Write-Host "JWT_SECRET configured: $([bool]$env:JWT_SECRET)"
```

Result:

```text
JWT_SECRET configured: True
```

The secret was not stored directly in the tracked
Compose configuration.

The PowerShell environment variable was scoped to
the current terminal process.

Recreated the services:

```powershell
docker compose config --quiet
docker compose down
docker compose up --build -d
```

---

## 10. Verification

Actual container status:

| Service | Status |
|---|---|
| db | Running and healthy |
| web | Running |

Relevant Gunicorn logs:

```text
[INFO] Starting gunicorn 23.0.0
[INFO] Listening at: http://127.0.0.1:8000 (7)
[INFO] Using worker: sync
[INFO] Booting worker with pid: 8
```

The missing JWT_SECRET error no longer appeared.

The web container remained running.

Result: FAULT 1 RESOLVED.

However, the next HTTP request exposed a separate
networking failure.

---

# FAULT 2 — INCORRECT GUNICORN BIND ADDRESS

## 11. Observed Symptom

Command:

```powershell
curl.exe --max-time 15 -i http://localhost:8000/health
```

Actual result:

```text
curl: (56) Recv failure: Connection was reset
```

No HTTP status or response body was received.

Unlike the first failure, the web container was
running and its Gunicorn worker had started.

---

## 12. Log Investigation

Command:

```powershell
docker compose logs --tail 20 web
```

Relevant log:

```text
[INFO] Listening at: http://127.0.0.1:8000 (7)
```

Docker Compose published host port 8000 to
container port 8000.

However, Gunicorn was listening only on the
container's internal loopback interface.

---

## 13. Root Cause

Inside a container, 127.0.0.1 refers to that
container's own loopback interface.

Binding Gunicorn exclusively to that address
prevented it from accepting traffic forwarded
through the container's external network interface.

Publishing a Docker port does not automatically
change an application's listening address.

---

## 14. Corrective Action

File modified:

```text
Dockerfile
```

Before:

```dockerfile
CMD gunicorn --bind 127.0.0.1:${PORT} --access-logfile - "notes:create_app('production')"
```

After:

```dockerfile
CMD gunicorn --bind 0.0.0.0:${PORT} --access-logfile - "notes:create_app('production')"
```

Only the binding address was changed.

The containers were rebuilt and recreated:

```powershell
docker compose down
docker compose up --build -d
```

---

## 15. Verification

Relevant Gunicorn log:

```text
[INFO] Listening at: http://0.0.0.0:8000 (7)
```

HTTP verification:

```powershell
curl.exe --max-time 15 -i http://localhost:8000/health
```

Actual response:

```text
HTTP/1.1 503 SERVICE UNAVAILABLE
Server: gunicorn
Content-Type: application/json
```

```json
{
  "error": {
    "code": "database_unavailable",
    "message": "The app cannot reach its database."
  }
}
```

Result: FAULT 2 RESOLVED.

Receiving an HTTP response demonstrated that
requests could now reach the application.

The HTTP 503 response exposed a third,
independent database connectivity problem.

---

# FAULT 3 — INCORRECT DATABASE HOSTNAME

## 16. Observed Symptom

The application returned:

```text
HTTP/1.1 503 SERVICE UNAVAILABLE
```

```json
{"error":{"code":"database_unavailable","message":"The app cannot reach its database."}}
```

The web container was running.

The PostgreSQL container was healthy.

The application accepted HTTP requests but
could not establish its required database connection.

---

## 17. Configuration Investigation

File inspected:

```text
docker-compose.yml
```

The DATABASE_URL for the web service used
localhost as the database hostname.

Redacted connection string:

```text
postgresql+psycopg://****:****@localhost:5432/****
```

The PostgreSQL service was defined using
the service name db.

---

## 18. Root Cause

Docker Compose runs the web and database
services in separate containers.

Inside the web container, localhost refers
to the web container itself.

PostgreSQL was running in the separate
db container.

The database hostname therefore needed to
resolve to the db service over the shared
Compose network.

---

## 19. Corrective Action

File modified:

```text
docker-compose.yml
```

Before:

```text
postgresql+psycopg://****:****@localhost:5432/****
```

After:

```text
postgresql+psycopg://****:****@db:5432/****
```

Only the hostname was changed.

Database credentials, driver, port, and database
name were unchanged.

Docker Compose's internal DNS resolves the db
service name to the appropriate container address.

Recreated the services:

```powershell
docker compose down
docker compose up --build -d
```

---

## 20. Final Verification

Command:

```powershell
curl.exe --max-time 15 -i http://localhost:8000/health
```

Actual response:

```text
HTTP/1.1 200 OK
Server: gunicorn
Date: Wed, 30 Dec 2026 19:31:39 GMT
Connection: close
Content-Type: application/json
Content-Length: 16

{"status":"ok"}
```

Result: FAULT 3 RESOLVED.

The application successfully responded to
its database-aware health endpoint.

All three deployment faults were corrected.

---

## 21. Failure Progression

```mermaid
flowchart TD
    A[Initial deployment] --> B[curl error 7]
    B --> C[Missing JWT_SECRET]
    C --> D[Configure JWT secret]
    D --> E[curl error 56]
    E --> F[Incorrect Gunicorn binding]
    F --> G[Bind to 0.0.0.0]
    G --> H[HTTP 503]
    H --> I[Incorrect database hostname]
    I --> J[Change localhost to db]
    J --> K[HTTP 200 OK]
```

---

## 22. Troubleshooting Summary

| Fault | Symptom | Root Cause | Correction | Evidence |
|---|---|---|---|---|
| JWT_SECRET | curl error 7 | Missing required environment variable | Supply JWT_SECRET | Worker starts and web stays running |
| Gunicorn binding | curl error 56 | Loopback-only listening address | Bind to 0.0.0.0 | HTTP response received |
| DATABASE_URL | HTTP 503 | Incorrect database hostname | Replace localhost with db | HTTP 200 and status ok |

---

## 23. Error Interpretation

| Error | Meaning in this exercise |
|---|---|
| curl error 7 | Could not establish a connection |
| curl error 56 | Connection reset while receiving data |
| Container exit code 3 | Gunicorn worker boot failure |
| HTTP 503 | Application reachable but a required dependency unavailable |
| HTTP 200 | Successful health request |

curl exit codes and HTTP response status codes
represent different layers of communication.

A connection failure does not necessarily
produce an HTTP response.

---

## 24. Comparison With AI’IPE

| Configuration | Broken Deploy Correction | AI’IPE Implementation |
|---|---|---|
| JWT_SECRET | Added required environment variable | Configured through environment |
| Gunicorn binding | Changed to 0.0.0.0 | Already configured correctly |
| Database hostname | Changed to db | Already configured correctly |
| PostgreSQL persistence | Named volume | postgres_data named volume |
| Production credentials | Independent configuration principle | Render environment variables |
| Health verification | Database-aware health endpoint | Application HTTP health endpoint |

An improvement for a future AI’IPE release would
be a separate database readiness endpoint.

The current AI’IPE health endpoint verifies that
the application responds to HTTP requests but
does not independently query PostgreSQL.

A readiness endpoint could provide stronger
evidence of database connectivity.

---

## 25. Security Considerations

- Never expose actual JWT secrets in documentation.
- Never commit production credentials.
- Redact database connection strings before sharing.
- Keep development and production credentials separate.
- Generate secrets using a secure random generator.
- Do not weaken startup validation to bypass errors.
- Restrict publicly accessible services appropriately.
- Avoid deleting persistent database volumes during
  routine troubleshooting.

Binding an application to 0.0.0.0 inside its
container is different from exposing the host port
to every network interface.

AI’IPE's local Compose configuration limits its
published application port to 127.0.0.1.

The practice application's port mapping publishes
port 8000 on all host interfaces by default.

---

## 26. Final Reflection

JWT_SECRET:

Connection failure -> container logs -> missing
required environment variable -> supplied JWT_SECRET
-> verified successful worker startup.

Gunicorn:

Connection reset -> Gunicorn logs and Dockerfile
-> loopback-only binding -> changed to 0.0.0.0
-> verified HTTP connectivity.

DATABASE_URL:

HTTP 503 -> Docker Compose inspection -> wrong
database hostname -> changed localhost to db
-> verified HTTP 200 OK.

---

## 27. Technical Interview Example

During my backend software engineering coursework,
I was given an intentionally broken containerized
Flask application with three independent deployment
faults.

I began by reproducing the failure and inspecting
container status and application logs.

I identified a missing JWT secret, an incorrect
Gunicorn listening address, and an invalid database
hostname within the Docker Compose network.

Rather than changing multiple settings at once,
I corrected each fault individually and verified
the resulting behavior.

The final health request returned HTTP 200 OK.

This exercise demonstrated systematic debugging,
container networking knowledge, configuration
management, and evidence-based verification.

---

## 28. Conclusion

The Maestro broken-deploy challenge was completed
successfully on December 30, 2026.

Maestro confirmed mastery of evidence-based
deployment troubleshooting.

All three faults were isolated, corrected, and
verified using actual container logs and HTTP results.

The exercise reinforced engineering practices
already applied during AI’IPE development.

Observe.

Diagnose.

Correct.

Verify.

Document.

---

[Return to Engineering Project Handbook](project-handbook.md)

[BE106 Final Review Guide](be106-final-review.md)

End of deployment troubleshooting evidence.