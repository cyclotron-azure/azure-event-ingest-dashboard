# Candidate Interview Exercise: Event Ingestion Dashboard

**Duration:** 40 minutes  
**Tech Stack:** React, Flask, PostgreSQL, Docker  
**Difficulty:** Mid-level (Azure Sr. Data Engineer / Full Stack)

---

## Overview

In this exercise, you'll troubleshoot and verify a full-stack event ingestion system. The application allows users to submit events via a web form and view them in a paginated table. The system includes a critical bug that you'll need to identify and fix.

**Your goal:** Bring up the complete stack, verify core functionality, identify the intentional bug, and explain the fix.

---

## Part 1: Environment Setup (5 minutes)

### 1.1 Clone and Configure

```bash
# Navigate to the project root
cd azure-event-ingest-dashboard

# Copy the example environment file
cp .env.example .env

# Verify .env contents (defaults should work for local development)
cat .env
```

Expected environment variables:
- `PGUSER`, `PGPASSWORD`, `PGDATABASE`, `PGHOST`, `PGPORT`
- `FLASK_ENV`, `FLASK_DEBUG`
- `REACT_APP_API_URL`

### 1.2 Bring Up the Stack

```bash
# Start all services (database, API, frontend)
docker-compose up --build
```

**Wait for all services to be healthy:**

- Database should be running and ready
- Flask API should start and listen on port 5000
- React frontend should compile and serve on port 3000

---

## Part 2: Verify Database Setup (5 minutes)

### 2.1 Check Database Connection

```bash
# In a new terminal, verify the database is running
docker-compose ps

# Check database logs
docker-compose logs db

# Verify the events table exists
docker exec events_db psql -U postgres -d events_db -c "\dt"

# Expected output:
#          List of relations
#  Schema | Name   | Type  | Owner
# --------+--------+-------+----------
#  public | events | table | postgres
```

### 2.2 Inspect Table Schema

```bash
# View the full schema of the events table
docker exec events_db psql -U postgres -d events_db -c "\d events"

# Expected columns:
# - id (SERIAL PRIMARY KEY)
# - source (VARCHAR)
# - event_type (VARCHAR)
# - payload (JSONB)
# - created_at (TIMESTAMPTZ DEFAULT NOW())
```

---

## Part 3: Verify API Endpoints (5 minutes)

### 3.1 Test Health Check

```bash
# Should return {"status": "ok"}
curl http://localhost:5000/health
```

### 3.2 Test GET /events (Should Fail Initially)

```bash
# This will likely return 500 (Internal Server Error) due to the bug
curl http://localhost:5000/events

# Check API logs to identify the issue
docker-compose logs api
```

**You will likely see a database connection error in the logs.**

### 3.3 Test POST /ingest (Should Fail Initially)

```bash
# Attempt to ingest an event
curl -X POST http://localhost:5000/ingest \
  -H "Content-Type: application/json" \
  -d '{
    "source": "test_source",
    "event_type": "test_event",
    "payload": {"test": "data"}
  }'

# Will also return 500 due to connection issue
```

---

## Part 4: Identify and Fix the Bug (20 minutes)

### 4.1 Analyze the Issue

**Symptom:** Both `/events` and `/ingest` endpoints return 500 with database connection errors.

**Debug Steps:**

1. **Check API logs for detailed error:**
   ```bash
   docker-compose logs api
   ```
   
   Look for errors like:
   - `could not translate host name ... to address`
   - `Connection refused`
   - `Authentication failed`

2. **Compare Environment Variables:**
   
   Look at `docker-compose.yml`:
   ```yaml
   environment:
     POSTGRES_HOST: db      # ← Note the name
     POSTGRES_PORT: 5432
     POSTGRES_USER: ...
     POSTGRES_PASSWORD: ...
     POSTGRES_DB: ...
   ```

   Look at `api/db.py`:
   ```python
   DB_HOST = os.getenv('POSTGRES_HOST', 'localhost')  # ← Reads from POSTGRES_HOST
   DB_PORT = os.getenv('POSTGRES_PORT', '5432')
   # ... but docker-compose provides 'PGHOST', not 'POSTGRES_HOST'!
   ```

3. **Identify the Root Cause:**
   
   The `docker-compose.yml` should provide standard PostgreSQL env vars (`PGHOST`, `PGPORT`, etc.), but `api/db.py` is reading non-standard names (`POSTGRES_HOST`, `POSTGRES_PORT`).
   
   **This mismatch causes the API to use incorrect (or default) values, leading to connection failure.**

### 4.2 Fix the Bug

You have two options. Choose one approach:

#### Option A: Fix `db.py` to Use Correct Env Var Names (Recommended)

Edit [api/db.py](api/db.py) and standardize to PostgreSQL conventions:

**Before:**
```python
DB_HOST = os.getenv('POSTGRES_HOST', 'localhost')
DB_PORT = os.getenv('POSTGRES_PORT', '5432')
DB_USER = os.getenv('POSTGRES_USER', 'postgres')
DB_PASSWORD = os.getenv('POSTGRES_PASSWORD', 'postgres')
DB_NAME = os.getenv('POSTGRES_DB', 'events_db')
```

**After:**
```python
DB_HOST = os.getenv('PGHOST', 'localhost')
DB_PORT = os.getenv('PGPORT', '5432')
DB_USER = os.getenv('PGUSER', 'postgres')
DB_PASSWORD = os.getenv('PGPASSWORD', 'postgres')
DB_NAME = os.getenv('PGDATABASE', 'events_db')
```

#### Option B: Update `docker-compose.yml` to Use `api/db.py`'s Expected Names

If you prefer not to change the API code, update the environment section in `docker-compose.yml`:

```yaml
api:
  environment:
    POSTGRES_HOST: db
    POSTGRES_PORT: 5432
    POSTGRES_USER: ${PGUSER:-postgres}
    POSTGRES_PASSWORD: ${PGPASSWORD:-postgres}
    POSTGRES_DB: ${PGDATABASE:-events_db}
```

### 4.3 Rebuild and Restart

After applying the fix:

```bash
# Rebuild the API container
docker-compose up --build

# Or restart just the API if only updating docker-compose.yml
docker-compose restart api
```

### 4.4 Verify the Fix

Once the services are running:

```bash
# Test /events endpoint
curl http://localhost:5000/events

# Expected response:
# {"items":[],"page":1,"size":10,"total":0}

# Test /ingest endpoint
curl -X POST http://localhost:5000/ingest \
  -H "Content-Type: application/json" \
  -d '{"source":"test","event_type":"login","payload":{}}'

# Expected response: HTTP 201 with inserted event data
```

---

## Part 5: Verify Frontend Integration (5 minutes)

### 5.1 Open the Application

1. Open **http://localhost:3000** in your browser
2. You should see:
   - **Title:** "Event Ingestion Dashboard"
   - **Left Panel:** "Ingest Event" form with three fields
   - **Right Panel:** Empty "Events" table

### 5.2 Submit a Test Event

1. Fill in the form:
   - **Source:** `mobile_app`
   - **Event Type:** `user_login`
   - **Payload:** `{"user_id": 123, "country": "US"}`

2. Click **Submit Event**
3. You should see a success message

### 5.3 Verify Event Appears in Table

1. The event should immediately appear in the table below
2. Verify columns: ID, Source, Event Type, Created At
3. The timestamp should be recent

### 5.4 Test Pagination

1. Submit 5–10 more events using the form (try different sources/types)
2. Navigate the pagination controls:
   - "← Previous" button should be disabled on page 1
   - "Next →" button should be enabled once you have > 10 events
   - Page indicator should show "Page 1 of X"
3. Click "Next →" to go to page 2
4. Verify events are different and counts are correct

---

## Part 6: Acceptance Criteria Checklist

Before declaring the exercise complete, verify all items:

- [ ] **Docker Setup**
  - [ ] `docker-compose up --build` succeeds
  - [ ] All three services are healthy (db, api, frontend)
  - [ ] No obvious errors in any service logs

- [ ] **Database**
  - [ ] `events` table exists
  - [ ] Table has columns: id, source, event_type, payload, created_at
  - [ ] Indexes are created

- [ ] **API Endpoints**
  - [ ] `GET /health` returns `{"status": "ok"}`
  - [ ] `POST /ingest` accepts valid JSON and inserts into database (201 response)
  - [ ] `GET /events` returns paginated results with correct structure

- [ ] **Bug Identification & Fix**
  - [ ] You identified the env var name mismatch (POSTGRES_* vs PG*)
  - [ ] You fixed the issue (either in db.py or docker-compose.yml)
  - [ ] API endpoints return 200/201 and work correctly after the fix

- [ ] **Frontend Integration**
  - [ ] React app is reachable and renders without errors
  - [ ] Form successfully submits events
  - [ ] Submitted events appear in the table immediately
  - [ ] Pagination works and shows correct totals
  - [ ] No console errors in browser developer tools

---

## Part 7: Time Management Notes

- **Setup:** 5 min (unpack, configure, docker-compose up)
- **Verification:** 10 min (check database, test endpoints)
- **Bug Fix:** 15–20 min (identify, understand, fix, verify)
- **Frontend Test:** 5 min (submit events, verify table, pagination)
- **Buffer:** remaining time for troubleshooting or exploring edge cases

**If you get stuck:**
- Check logs first: `docker-compose logs <service_name>`
- Ensure all environment variables are correctly set
- Verify database is reachable: `docker exec events_db pg_isready`
- Confirm no port conflicts (3000, 5000, 5432)

---

## Part 8: Expected Output Examples

### Successful Event Ingest
```json
{
  "id": 1,
  "source": "mobile_app",
  "event_type": "user_login",
  "payload": {"user_id": 123, "country": "US"},
  "created_at": "2025-12-17T14:30:45.123456+00:00"
}
```

### Successful Events List
```json
{
  "items": [
    {
      "id": 3,
      "source": "web_app",
      "event_type": "page_view",
      "payload": {"page": "/dashboard"},
      "created_at": "2025-12-17T14:32:10.000000+00:00"
    },
    {
      "id": 2,
      "source": "mobile_app",
      "event_type": "user_login",
      "payload": {"user_id": 123},
      "created_at": "2025-12-17T14:31:05.000000+00:00"
    }
  ],
  "page": 1,
  "size": 10,
  "total": 2
}
```

---

## Summary

This exercise tests your ability to:
1. **Troubleshoot** a complex multi-service system
2. **Identify** configuration mismatches and environment variable issues
3. **Debug** database connectivity problems
4. **Verify** end-to-end functionality across frontend, API, and database
5. **Explain** the root cause and the fix

Good luck! 🚀
