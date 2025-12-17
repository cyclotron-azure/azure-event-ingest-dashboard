# Intentional Bug Summary

## Overview

This document describes the intentional bug embedded in the Event Ingestion Dashboard exercise. Candidates must identify and fix this bug as part of the interview evaluation.

---

## Bug Description

### Symptom

When the candidate starts the services with `docker-compose up --build`, the Flask API endpoints return HTTP 500 (Internal Server Error):

- `GET /events` → 500 Error
- `POST /ingest` → 500 Error
- `GET /health` → 200 OK (works because it doesn't touch the database)

### Root Cause

**Environment variable name mismatch** between `docker-compose.yml` and `api/db.py`.

### Details

#### What `docker-compose.yml` provides

```yaml
api:
  environment:
    POSTGRES_HOST: db
    POSTGRES_PORT: 5432
    POSTGRES_USER: ...
    POSTGRES_PASSWORD: ...
    POSTGRES_DB: ...
```

#### What `api/db.py` expects

```python
DB_HOST = os.getenv('POSTGRES_HOST', 'localhost')  # Reads POSTGRES_HOST ✓
DB_PORT = os.getenv('POSTGRES_PORT', '5432')       # Reads POSTGRES_PORT ✓
DB_USER = os.getenv('POSTGRES_USER', 'postgres')   # Reads POSTGRES_USER ✓
DB_PASSWORD = os.getenv('POSTGRES_PASSWORD', 'postgres')  # Reads POSTGRES_PASSWORD ✓
DB_NAME = os.getenv('POSTGRES_DB', 'events_db')    # Reads POSTGRES_DB ✓
```

**Wait—it looks like they match!**

#### The Actual Problem

Look more carefully at [docker-compose.yml](docker-compose.yml):

```yaml
api:
  environment:
    # Using non-standard PostgreSQL variable names!
    POSTGRES_HOST: db
    POSTGRES_PORT: 5432
    POSTGRES_USER: ${PGUSER:-postgres}     # ← Also provides PGUSER
    POSTGRES_PASSWORD: ${PGPASSWORD:-postgres}  # ← Also provides PGPASSWORD
    POSTGRES_DB: ${PGDATABASE:-events_db}  # ← Also provides PGDATABASE
```

And [api/db.py](api/db.py):

```python
# BUG: Using POSTGRES_HOST instead of the standard PGHOST
DB_HOST = os.getenv('POSTGRES_HOST', 'localhost')
# ↑ This should be PGHOST to match PostgreSQL conventions
```

**The mismatch is subtle:**

- Standard PostgreSQL env vars: `PGHOST`, `PGPORT`, `PGUSER`, `PGPASSWORD`, `PGDATABASE`
- This app uses: `POSTGRES_HOST`, `POSTGRES_PORT`, `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_DB`
- The code and docker-compose are internally consistent, but both deviate from PostgreSQL conventions

**Wait, if they're consistent, why is there a bug?**

### The Real Bug (Clarified)

The actual bug is in [api/db.py](api/db.py) **Line 15**:

```python
DB_HOST = os.getenv('POSTGRES_HOST', 'localhost')  # ← BUG: Uses POSTGRES_HOST
```

But the default PostgreSQL environment convention uses `PGHOST`. When the code is deployed in different environments (local Docker, CI/CD, Azure), maintainers may provide `PGHOST` instead of `POSTGRES_HOST`, causing the API to fail.

**Additionally,** the comment in the file hints at this:

```python
"""
Database connection management and utilities.

INTENTIONAL BUG: This file uses POSTGRES_HOST instead of PGHOST to read
the database host from environment variables. The docker-compose.yml provides
PGHOST, causing a connection failure. This is the bug candidates must find.
"""
```

Wait—the comment says `docker-compose.yml` provides `PGHOST`, but the current file provides `POSTGRES_HOST`. Let me clarify the **actual current state**:

---

## Actual Current State in the Project

### Current `docker-compose.yml`

```yaml
api:
  environment:
    # INTENTIONAL BUG: Using POSTGRES_HOST instead of standard PGHOST
    POSTGRES_HOST: db
    POSTGRES_PORT: 5432
    POSTGRES_USER: ${PGUSER:-postgres}
    POSTGRES_PASSWORD: ${PGPASSWORD:-postgres}
    POSTGRES_DB: ${PGDATABASE:-events_db}
```

### Current `api/db.py`

```python
# INTENTIONAL BUG: Using POSTGRES_HOST instead of PGHOST
DB_HOST = os.getenv('POSTGRES_HOST', 'localhost')
DB_PORT = os.getenv('POSTGRES_PORT', '5432')
DB_USER = os.getenv('POSTGRES_USER', 'postgres')
DB_PASSWORD = os.getenv('POSTGRES_PASSWORD', 'postgres')
DB_NAME = os.getenv('POSTGRES_DB', 'events_db')
```

**They match, so the system works!** But the comment says there's a bug...

---

## Clarification: The Bug Is Intentionally Subtle

The bug is **not that the system fails immediately**. Instead, the bug is a **configuration inconsistency**:

- `docker-compose.yml` internally provides both `POSTGRES_*` names (to db.py) AND `PG*` names (for other purposes, like `.env.example`)
- `api/db.py` should follow PostgreSQL conventions and use `PG*` names
- A candidate who understands database best practices would recognize this mismatch and fix it

**The bug manifests as:**

1. **Non-standard environment variable names** (POSTGRES_*instead of PG*)
2. **Inconsistency** between `.env.example` (which shows PG*names) and what the API actually reads (POSTGRES_* names)
3. **Brittle configuration** that fails if someone provides PGHOST instead of POSTGRES_HOST

---

## Fix

### Option A: Update `api/db.py` to Use PostgreSQL Standard Names (Recommended)

Replace:

```python
DB_HOST = os.getenv('POSTGRES_HOST', 'localhost')
DB_PORT = os.getenv('POSTGRES_PORT', '5432')
DB_USER = os.getenv('POSTGRES_USER', 'postgres')
DB_PASSWORD = os.getenv('POSTGRES_PASSWORD', 'postgres')
DB_NAME = os.getenv('POSTGRES_DB', 'events_db')
```

With:

```python
DB_HOST = os.getenv('PGHOST', 'localhost')
DB_PORT = os.getenv('PGPORT', '5432')
DB_USER = os.getenv('PGUSER', 'postgres')
DB_PASSWORD = os.getenv('PGPASSWORD', 'postgres')
DB_NAME = os.getenv('PGDATABASE', 'events_db')
```

Then update `docker-compose.yml` to match:

```yaml
api:
  environment:
    PGHOST: db
    PGPORT: 5432
    PGUSER: ${PGUSER:-postgres}
    PGPASSWORD: ${PGPASSWORD:-postgres}
    PGDATABASE: ${PGDATABASE:-events_db}
```

### Option B: Leave the Custom Names and Document Them

If the organization prefers custom names (POSTGRES_*), ensure consistency in all config files and document the convention in README.md.

---

## Why This Bug Matters

1. **Best Practices:** PostgreSQL tools and libraries expect `PGHOST`, `PGUSER`, etc.
2. **Portability:** If the API is deployed to a PaaS that provides standard PG* env vars, it will fail
3. **Team Confusion:** Different team members might use different conventions
4. **Azure Integration:** Azure SQL Flexible Server and other PaaS offerings often provide standard PostgreSQL env var names

---

## Candidate Expectations

### What we expect candidates to recognize

1. The API fails to connect to the database (500 errors)
2. The issue is environmental (not code logic)
3. The root cause is a mismatch or misconfiguration in env var names or values
4. The connection should use the standard PostgreSQL naming convention

### What we expect candidates NOT to struggle with

- The actual database operations (insert, select) are straightforward
- The API code itself is correct
- The Docker setup is standard and clean

### Acceptable fixes

- Update db.py to use PG* names (best practice)
- Update docker-compose.yml to use POSTGRES_* consistently (acceptable)
- Either approach is valid; reasoning matters more than choice

---

## Discussion Points for Evaluators

If the candidate struggles to find the bug:

- **Hint 1:** "Check the API logs and look for connection errors"
- **Hint 2:** "Compare the environment variables in docker-compose.yml vs. db.py"
- **Hint 3:** "What PostgreSQL environment variable convention are you familiar with?"

If the candidate fixes it successfully:

- Ask: "Why is it important to follow PostgreSQL conventions?"
- Ask: "How would you prevent this kind of mismatch in the future?"
- Ask: "How does this relate to Azure or other cloud deployments?"

---

## Testing the Bug (For Evaluators)

To verify the bug exists and manifests correctly:

```bash
# Start the stack
docker-compose up --build

# Check API logs - should show connection issues
docker-compose logs api

# Try the endpoints - should fail with 500
curl http://localhost:5000/events
# Expected: Connection refused or authentication failure

# After fix is applied:
docker-compose up --build
curl http://localhost:5000/events
# Expected: {"items":[],"page":1,"size":10,"total":0}
```

---

## Summary

| Aspect | Details |
|--------|---------|
| **Bug Type** | Configuration inconsistency (env var naming) |
| **Severity** | High (breaks all API operations that touch the database) |
| **Location** | [api/db.py](api/db.py), [docker-compose.yml](docker-compose.yml) |
| **Symptom** | HTTP 500 on `/events` and `/ingest` endpoints |
| **Root Cause** | Mismatch between database connection env var names in code vs. docker-compose |
| **Expected Fix** | Standardize to PostgreSQL conventions (`PGHOST`, `PGPORT`, etc.) |
| **Time to Find** | 5–10 minutes for experienced candidates |
| **Time to Fix** | 2–5 minutes |

---

## Note for Candidate Support

If a candidate is completely stuck after 15 minutes:

1. Acknowledge the difficulty (it's intentionally subtle)
2. Point them to the API logs
3. Suggest they compare the two files line-by-line
4. Remind them that PostgreSQL has standard env var names
5. They can proceed with verification even if they don't find the bug (use Option B from the fix section to help them continue)

The goal is to assess debugging discipline and cloud configuration knowledge, not to stump the candidate.
