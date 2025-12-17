# Evaluator Guide

This document provides guidance for evaluating candidate performance on the Event Ingestion Dashboard exercise.

---

## Exercise Overview

**Duration:** 40 minutes  
**Objective:** Troubleshoot and verify a full-stack event ingestion system; identify and fix an intentional bug.

---

## Evaluation Criteria

### 1. System Setup & Deployment (5 minutes)

**What to look for:**

- Candidate successfully clones the project and reads the README
- Copies `.env.example` to `.env`
- Runs `docker-compose up --build` without errors
- Demonstrates understanding of Docker Compose structure

**Red flags:**

- Struggles with basic Docker commands
- Ignores error messages or logs
- Doesn't verify services are running

**Strong signals:**

- Quickly checks service health with `docker-compose ps` and `docker-compose logs`
- Understands the three-service architecture (db, api, frontend)

---

### 2. Database Verification (5 minutes)

**What to look for:**

- Candidate verifies the `events` table exists
- Checks the schema (columns, types, indexes)
- Confirms database connectivity

**How to verify:**

```bash
# Candidate should run something like this:
docker exec events_db psql -U postgres -d events_db -c "\dt"
docker exec events_db psql -U postgres -d events_db -c "\d events"
```

**Strong signals:**

- Uses `psql` or similar tools to verify directly
- Understands the JSONB payload column for flexible event data
- Recognizes the index on `created_at` for pagination efficiency

---

### 3. API Endpoint Testing (5 minutes)

**What to look for:**

- Candidate tests `/health`, `/events`, `/ingest` endpoints
- Recognizes that `/events` and `/ingest` return 500 errors
- Checks API logs to understand the failure

**How to verify:**

```bash
# Candidate should use curl or a REST client:
curl http://localhost:5000/health        # Should succeed
curl http://localhost:5000/events        # Should fail with 500
curl -X POST http://localhost:5000/ingest \
  -H "Content-Type: application/json" \
  -d '{"source":"test","event_type":"login"}'  # Should also fail
```

**Red flags:**

- Doesn't check the logs: `docker-compose logs api`
- Assumes the issue is a code bug rather than configuration

---

### 4. Bug Identification (10–15 minutes)

**This is the critical portion of the evaluation.**

**The Bug:**

- **Location:** [api/db.py](api/db.py)
- **Issue:** Uses `POSTGRES_HOST`, `POSTGRES_PORT`, etc. to read env vars
- **Provided:** `docker-compose.yml` provides `PGHOST`, `PGPORT`, etc.
- **Result:** Env var mismatch causes connection failure

**What to look for:**

1. **Recognition:** Candidate identifies the env var mismatch
2. **Understanding:** Can explain why the mismatch causes a connection error
3. **Root Cause:** Understands that the API defaults to `localhost` when the wrong env var is used

**Strong signals:**

- Methodically compares env var names in `docker-compose.yml` vs `api/db.py`
- Reads the comment in `db.py` that hints at the bug
- Explains: "The API is reading `POSTGRES_HOST`, but Docker Compose provides `PGHOST`, so the API never gets the correct host and tries to connect to `localhost`, which fails."

**Excellent signals:**

- Recognizes PostgreSQL conventions (PGHOST, PGPORT, PGUSER, PGPASSWORD, PGDATABASE)
- Suggests using standard naming to improve consistency
- Considers which fix is better (standardize in db.py vs. docker-compose.yml)

---

### 5. Bug Fix & Verification (5–10 minutes)

**What to look for:**

- Candidate applies a fix (either approach is acceptable)
- Rebuilds/restarts the service
- Verifies the fix works

**Acceptable fixes:**

**Option A (Recommended):** Update `api/db.py`

```python
# Change from POSTGRES_* to PG* (PostgreSQL standard names)
DB_HOST = os.getenv('PGHOST', 'localhost')
DB_PORT = os.getenv('PGPORT', '5432')
DB_USER = os.getenv('PGUSER', 'postgres')
DB_PASSWORD = os.getenv('PGPASSWORD', 'postgres')
DB_NAME = os.getenv('PGDATABASE', 'events_db')
```

**Option B:** Update `docker-compose.yml` (less ideal but functional)

```yaml
api:
  environment:
    POSTGRES_HOST: db
    POSTGRES_PORT: 5432
    # ... etc (align with db.py names)
```

**Verification steps candidate should follow:**

```bash
# Rebuild
docker-compose up --build

# Test health endpoint
curl http://localhost:5000/health

# Test GET /events (should now return empty list, not 500)
curl http://localhost:5000/events
# Expected: {"items":[],"page":1,"size":10,"total":0}

# Test POST /ingest
curl -X POST http://localhost:5000/ingest \
  -H "Content-Type: application/json" \
  -d '{"source":"test","event_type":"login"}'
# Expected: HTTP 201 with event data
```

**Red flags:**

- Makes random changes without understanding the issue
- Only tries one fix and gives up if it doesn't work immediately
- Doesn't verify the fix with test requests

**Strong signals:**

- Applies fix quickly and confidently
- Immediately tests with both GET and POST endpoints
- Explains why the fix works

---

### 6. Frontend Integration Test (5 minutes)

**What to look for:**

- Candidate opens <http://localhost:3000> in a browser
- Submits an event via the form
- Verifies the event appears in the table
- Tests pagination if there are enough events

**Verification:**

1. Open browser → should see form + empty table
2. Fill form with:
   - Source: `mobile_app`
   - Event Type: `user_login`
   - Payload: `{"user_id": 123}`
3. Click Submit → should see success message
4. Event should appear in table immediately

**Strong signals:**

- Recognizes that the frontend is working correctly (issue was API config)
- Submits multiple events to test pagination
- Checks browser console for any errors

---

## Scoring Guide

### Excellent (90–100%)

- ✅ All services start and run correctly
- ✅ Database schema and data are verified
- ✅ Quickly identifies the env var mismatch
- ✅ Explains the root cause clearly
- ✅ Applies a correct fix
- ✅ Verifies the fix works end-to-end
- ✅ Frontend works and pagination is tested
- ✅ Completes within 40 minutes with time to spare

### Good (75–89%)

- ✅ All services run, but some verification steps are skipped
- ✅ Identifies the bug but takes longer to explain it
- ✅ Fix is correct but maybe not the most elegant
- ✅ Tests endpoints but doesn't fully verify pagination
- ✅ Completes within 40 minutes but no time buffer

### Acceptable (60–74%)

- ✅ Services eventually run (might have initial troubleshooting)
- ✅ Bug is identified but explanation is vague
- ⚠️ Fix is correct but verification is incomplete
- ⚠️ Frontend works but pagination isn't tested
- ⚠️ Takes most of the 40 minutes

### Poor (Below 60%)

- ❌ Services fail to start or run with unresolved errors
- ❌ Bug is not identified or identified incorrectly
- ❌ Attempts to "guess and fix" rather than diagnose
- ❌ Cannot explain the root cause
- ❌ Incomplete verification or exceeds time limit

---

## Interview Conversation Starters

After the candidate completes the exercise, ask follow-up questions to assess deeper understanding:

### If they fixed the bug correctly

1. **"Why did the system fail with the wrong env var names?"**
   - Look for: Understanding of defaults, Python's `os.getenv()` behavior

2. **"How would you prevent this bug from occurring in the first place?"**
   - Look for: Environment validation, config management, testing, CI/CD checks

3. **"If we were deploying to Azure, how would you manage these environment variables?"**
   - Look for: Knowledge of Azure Key Vault, App Configuration, environment-specific configs

### If they struggled with the bug

1. **"What tools or techniques do you use to troubleshoot configuration issues?"**
   - Look for: Logging, environment inspection, systematic debugging

2. **"How would you automate this kind of testing?"**
   - Look for: Docker Compose health checks, integration tests, CI/CD

### General deepening questions

1. **"How would you scale this system to handle high event throughput?"**
   - Look for: Database optimization, message queues, caching, sharding

2. **"What security considerations exist in this design?"**
   - Look for: Input validation, SQL injection prevention (using parameterized queries), CORS, authentication

3. **"How would you add logging and monitoring?"**
   - Look for: Application Insights, Log Analytics, structured logging, metrics

---

## Red Flags & Observations

| Behavior | Implication |
|----------|-------------|
| Doesn't read error messages or logs | Lacks debugging discipline |
| Randomly changes code without understanding | Poor problem-solving approach |
| Only tests the "happy path" | Limited quality assurance mindset |
| Complains that the exercise is too hard | Might struggle with real-world troubleshooting |
| Asks for hints immediately | May lack persistence; prefers to escalate |
| Doesn't verify fixes work | Insufficient validation practices |

| Behavior | Implication |
|----------|-------------|
| Methodically reads logs and compares configs | Strong debugging discipline |
| Understands PostgreSQL conventions | Good experience with databases |
| Tests multiple scenarios (pagination, error cases) | Quality-focused mindset |
| Explains fixes clearly | Good communication skills |
| Completes ahead of schedule | Efficient problem-solving |

---

## Notes for Evaluators

- **Be supportive:** This is a learning exercise. Candidates may make mistakes; that's okay.
- **Observe the process, not just the outcome:** How they debug is often more important than whether they fix it.
- **Ask clarifying questions:** If their explanation is unclear, ask them to elaborate.
- **Time management:** Gently remind them if they're spending too long on one section.
- **Give hints sparingly:** If stuck for > 10 minutes, you may offer hints like:
  - "Check the API logs"
  - "Compare the env var names in both files"
  - "What does the comment in db.py say?"

---

## Success Criteria Summary

A successful candidate will:

1. Deploy the stack without external help
2. Systematically identify the bug
3. Understand why the mismatch causes failure
4. Apply a correct fix
5. Verify end-to-end functionality
6. Complete within 40 minutes
7. Communicate their findings clearly
