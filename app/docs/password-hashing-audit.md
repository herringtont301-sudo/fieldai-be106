# Password hashing audit

I checked the local FieldAI database at `instance/dev.db` in read-only mode
after implementing registration in commit `d6173d0`.

- The `users` table had no legacy `password` column.
- I checked one user row. Its `password_hash` matched the expected scrypt
  format. Zero rows were flagged for review.
- Werkzeug's `check_password_hash()` returned `True` for the correct test
  password and `False` for an incorrect password.
  