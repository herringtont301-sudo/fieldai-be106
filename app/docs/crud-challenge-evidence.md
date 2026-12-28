# FieldAI - Unit 3 Full CRUD Challenge

## Environment

- Test date: December 27, 2026 (Central Time)
- Branch: unit3-core-resource
- Baseline commit: c48a1dd
- Windows, PowerShell, Python 3.14, Flask, SQLite
- Inspector A: user ID 6
- Inspector B: user ID 7
- Admin: user ID 4
- All inspection records used for testing are synthetic.

## 1. Create and Read

Maestro confirmed the successful creation of inspection 52.
The original POST transcript is not reproduced here.

Verified read-back:

```powershell
curl.exe -sS -i -X GET "http://127.0.0.1:5000/api/inspections/52" -H "Authorization: Bearer $tokenA"
```

Actual response:

HTTP/1.1 200 OK

{"claim_number":"CLM-CRUD-CHALLENGE-001","created_at":"2026-12-27T23:39:23","id":52,"inspection_date":"2026-12-29","property_address":"123 CRUD Challenge Test Lane","status":"scheduled","user_id":6}

Result: PASS. Ownership is assigned by the server from g.user_id.

## 2. Owner PATCH

```powershell
$patchBody = @{
    property_address = "456 CRUD Challenge Updated Lane"
    inspection_date = "2026-12-30"
} | ConvertTo-Json

$patchBody | curl.exe -sS -i -X PATCH "http://127.0.0.1:5000/api/inspections/52" -H "Authorization: Bearer $tokenA" -H "Content-Type: application/json" --data-binary "@-"
```

Actual response:

HTTP/1.1 200 OK

{"claim_number":"CLM-CRUD-CHALLENGE-001","created_at":"2026-12-27T23:39:23","id":52,"inspection_date":"2026-12-30","property_address":"456 CRUD Challenge Updated Lane","status":"scheduled","user_id":6}

Follow-up verification:

```powershell
curl.exe -sS -i -X GET "http://127.0.0.1:5000/api/inspections/52" -H "Authorization: Bearer $tokenA"
```

HTTP/1.1 200 OK

{"claim_number":"CLM-CRUD-CHALLENGE-001","created_at":"2026-12-27T23:39:23","id":52,"inspection_date":"2026-12-30","property_address":"456 CRUD Challenge Updated Lane","status":"scheduled","user_id":6}

Result: PASS. Updates persisted and ownership remained unchanged.

## 3. Non-Owner PATCH

Maestro confirmed that Inspector B received 403 FORBIDDEN
when attempting to modify inspection 52.

The original transcript is not reproduced here.

Result: PASS. Unauthorized modifications were rejected.

## 4. Owner DELETE

```powershell
curl.exe -sS -i -X DELETE "http://127.0.0.1:5000/api/inspections/52" -H "Authorization: Bearer $tokenA"
```

Actual response:

HTTP/1.1 204 NO CONTENT

Empty response body.

Follow-up verification:

```powershell
curl.exe -sS -i -X GET "http://127.0.0.1:5000/api/inspections/52" -H "Authorization: Bearer $tokenA"
```

HTTP/1.1 404 NOT FOUND

{"code":"NOT_FOUND","message":"Inspection not found"}

Result: PASS. Deletion persisted.

## 5. Non-Owner DELETE

Create a separate test inspection:

```powershell
$deleteChallengeBody = @{
    claim_number = "CLM-CRUD-CHALLENGE-DELETE-002"
    property_address = "Non-Owner Delete Test Property 2"
    inspection_date = "2026-12-31"
} | ConvertTo-Json

$resp = $deleteChallengeBody | curl.exe -sS -X POST "http://127.0.0.1:5000/api/inspections" -H "Authorization: Bearer $tokenA" -H "Content-Type: application/json" --data-binary "@-"
$resp
```

Actual response body:

{"claim_number":"CLM-CRUD-CHALLENGE-DELETE-002","created_at":"2026-12-28T00:04:18","id":54,"inspection_date":"2026-12-31","property_address":"Non-Owner Delete Test Property 2","status":"scheduled","user_id":6}

The POST command did not capture the HTTP status.

Verify existence:

```powershell
curl.exe -sS -i -X GET "http://127.0.0.1:5000/api/inspections/54" -H "Authorization: Bearer $tokenA"
```

HTTP/1.1 200 OK

{"claim_number":"CLM-CRUD-CHALLENGE-DELETE-002","created_at":"2026-12-28T00:04:18","id":54,"inspection_date":"2026-12-31","property_address":"Non-Owner Delete Test Property 2","status":"scheduled","user_id":6}

Unauthorized DELETE attempt:

```powershell
curl.exe -sS -i -X DELETE "http://127.0.0.1:5000/api/inspections/54" -H "Authorization: Bearer $tokenB"
```

HTTP/1.1 403 FORBIDDEN

{"code":"FORBIDDEN","message":"Access denied"}

Verify preservation:

```powershell
curl.exe -sS -i -X GET "http://127.0.0.1:5000/api/inspections/54" -H "Authorization: Bearer $tokenA"
```

HTTP/1.1 200 OK

{"claim_number":"CLM-CRUD-CHALLENGE-DELETE-002","created_at":"2026-12-28T00:04:18","id":54,"inspection_date":"2026-12-31","property_address":"Non-Owner Delete Test Property 2","status":"scheduled","user_id":6}

Result: PASS. The unauthorized DELETE caused no record change.

## 6. Unauthenticated Access

```powershell
curl.exe -sS -i -X GET "http://127.0.0.1:5000/api/inspections/54"
```

HTTP/1.1 401 UNAUTHORIZED
WWW-Authenticate: Bearer

{"code":"UNAUTHORIZED","message":"valid bearer token required"}

```powershell
$unauthBody = @{
    claim_number = "CLM-CRUD-CHALLENGE-UNAUTH-001"
    property_address = "401 Test Lane"
    inspection_date = "2027-01-01"
} | ConvertTo-Json

$unauthBody | curl.exe -sS -i -X POST "http://127.0.0.1:5000/api/inspections" -H "Content-Type: application/json" --data-binary "@-"
```

HTTP/1.1 401 UNAUTHORIZED
WWW-Authenticate: Bearer

{"code":"UNAUTHORIZED","message":"valid bearer token required"}

Database verification before and after:

```powershell
sqlite3 instance/dev.db "SELECT COUNT(*) AS total_inspections FROM inspections; SELECT COUNT(*) AS unauthorized_records FROM inspections WHERE claim_number = 'CLM-CRUD-CHALLENGE-UNAUTH-001';"
```

Before: 54 total inspections, 0 unauthorized records.
After: 54 total inspections, 0 unauthorized records.

Result: PASS. No unauthorized creation occurred.

## 7. Pagination

```powershell
curl.exe -sS -i "http://127.0.0.1:5000/api/inspections?page=1&per_page=2" -H "Authorization: Bearer $tokenA"
```

HTTP/1.1 200 OK

{"items":[{"claim_number":"CLM-TEST-001","created_at":"2026-12-26T02:08:41","id":1,"inspection_date":"2026-12-29","property_address":"123 Updated Test Property Lane","status":"scheduled","user_id":6},{"claim_number":"CLM-VALIDATION-001","created_at":"2026-12-27T21:17:41","id":3,"inspection_date":"2026-12-29","property_address":"Validation Test Property","status":"scheduled","user_id":6}],"page":1,"pages":27,"per_page":2,"total":53}

Result: PASS. Page size, metadata, and owner-scoped results
were verified.

## 8. Admin Authorization

Normal inspector:

```powershell
curl.exe -sS -i "http://127.0.0.1:5000/api/auth/admin" -H "Authorization: Bearer $tokenA"
```

HTTP/1.1 403 FORBIDDEN

{"code":"FORBIDDEN","message":"admin access required"}

Authorized admin:

```powershell
curl.exe -sS -i "http://127.0.0.1:5000/api/auth/admin" -H "Authorization: Bearer $tokenAdmin"
```

HTTP/1.1 200 OK

{"message":"admin access granted"}

Result: PASS. The database role check enforces admin authorization.

## Security Rules

- 401: Missing, invalid, or expired authentication credentials.
- 403: Authenticated user lacks permission.
- 404: Requested inspection does not exist.
- 400: Invalid request fields or values.
- Ownership is assigned from g.user_id.
- Client-supplied ownership changes are rejected.
- Admin permissions are enforced using the database role.
- Pagination is validated and restricted to the authenticated owner.

## Conclusion

Maestro confirmed Unit 3 challenge mastery.

All required CRUD, ownership, authentication, authorization,
pagination, and database preservation checks passed.

No application code changes or migrations were required
during the final challenge.

Passwords and raw JWTs are intentionally excluded.
Response transcripts retain the observed HTTP status and JSON body,
with routine HTTP headers omitted for readability.
