# Quick Reference & Cheat Sheet

Handy commands and references for the interview exercise.

---

## Essential Docker Commands

```bash
# Start all services (build if needed)
docker-compose up --build

# Stop services
docker-compose down

# View running services
docker-compose ps

# View logs for a specific service
docker-compose logs db      # Database
docker-compose logs api     # Flask API
docker-compose logs frontend   # React

# Follow logs in real-time
docker-compose logs -f api

# Execute a command in a container
docker exec events_db psql -U postgres -d events_db -c "SELECT COUNT(*) FROM events"

# Stop and remove volumes
docker-compose down -v
```

---

## PostgreSQL / psql Commands

```bash
# List tables
\dt

# Describe a table
\d events

# Run a query
SELECT * FROM events LIMIT 10;

# Count rows
SELECT COUNT(*) FROM events;

# Show columns
\d+ events

# Exit psql
\q
```

---

## API Testing with curl

```bash
# GET /health
curl http://localhost:5000/health

# GET /events (page 1, size 10)
curl "http://localhost:5000/events?page=1&size=10"

# POST /ingest
curl -X POST http://localhost:5000/ingest \
  -H "Content-Type: application/json" \
  -d '{
    "source": "mobile_app",
    "event_type": "user_login",
    "payload": {"user_id": 123}
  }'

# With verbose output
curl -v http://localhost:5000/events

# Save response to file
curl http://localhost:5000/events > response.json
```

---

## Debugging Checklist

When something fails, check in this order:

- [ ] **Are all services running?**

  ```bash
  docker-compose ps
  ```

- [ ] **Check the logs**

  ```bash
  docker-compose logs api  # Usually the culprit
  ```

- [ ] **Is the database ready?**

  ```bash
  docker-compose logs db | grep "ready to accept"
  ```

- [ ] **Can you reach the API?**

  ```bash
  curl http://localhost:5000/health
  ```

- [ ] **Are ports available?**

  ```bash
  lsof -i :3000   # React port
  lsof -i :5000   # API port
  lsof -i :5432   # Database port
  ```

- [ ] **Check environment variables**

  ```bash
  docker exec events_api env | grep POSTGRES
  docker exec events_api env | grep PG
  ```

- [ ] **Database connectivity from API**

  ```bash
  docker exec events_api psql -h db -U postgres -d events_db -c "SELECT 1"
  ```

---

## Environment Variables Reference

### Standard PostgreSQL Names (Recommended)

```
PGHOST=localhost
PGPORT=5432
PGUSER=postgres
PGPASSWORD=postgres
PGDATABASE=events_db
```

### Non-Standard Names (Used in This Project)

```
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
POSTGRES_USER=postgres
POSTGRES_PASSWORD=postgres
POSTGRES_DB=events_db
```

**Pro Tip:** This difference is the intentional bug!

---

## Common Error Messages & Solutions

| Error | Cause | Solution |
|-------|-------|----------|
| `Connection refused` | API can't reach database | Check if db service is running and healthy |
| `404 Not Found` | Wrong endpoint | Verify URL (e.g., `/events` not `/event`) |
| `500 Internal Server Error` | Database or query error | Check API logs: `docker-compose logs api` |
| `CORS error` | Frontend blocked | Ensure flask-cors is enabled in app.py |
| `Port already in use` | Port conflict | Kill process or change port in docker-compose |
| `Invalid JSON` | Malformed payload | Validate JSON: `echo '...' \| jq` |

---

## Code Locations & Quick Links

| Component | File | Purpose |
|-----------|------|---------|
| React App | `frontend/src/App.jsx` | Main component |
| Form | `frontend/src/components/IngestForm.jsx` | Event submission |
| Table | `frontend/src/components/EventsTable.jsx` | Event display |
| API Routes | `api/app.py` | Endpoints |
| Database Config | `api/db.py` | **← Bug is here** |
| Database Queries | `api/models.py` | Insert/select logic |
| Schema | `db/init.sql` | Table definition |

---

## File Comparison (For Finding the Bug)

```bash
# View lines related to database config in docker-compose
grep -n "POSTGRES\|PGHOST" docker-compose.yml

# View lines in api/db.py
grep -n "POSTGRES\|PGHOST" api/db.py

# Compare with diff (conceptual):
# docker-compose provides: POSTGRES_HOST=db
# api/db.py reads: os.getenv('POSTGRES_HOST')
# But PostgreSQL convention uses: PGHOST
```

---

## Expected API Responses

### POST /ingest Success (201 Created)

```json
{
  "id": 1,
  "source": "mobile_app",
  "event_type": "user_login",
  "payload": {"user_id": 123},
  "created_at": "2025-12-17T14:30:45.123456+00:00"
}
```

### GET /events Success (200 OK)

```json
{
  "items": [
    {
      "id": 3,
      "source": "web_app",
      "event_type": "page_view",
      "payload": {"page": "/home"},
      "created_at": "2025-12-17T14:32:10.000000+00:00"
    }
  ],
  "page": 1,
  "size": 10,
  "total": 3
}
```

### GET /health Success (200 OK)

```json
{
  "status": "ok"
}
```

### Error Response (500)

```json
{
  "error": "Database connection failed"
}
```

### Bad Request (400)

```json
{
  "error": "Missing required fields: source, event_type"
}
```

---

## Browser DevTools Tips

When testing the React frontend:

1. **Check Console for errors:**
   - Right-click → Inspect → Console tab
   - Look for fetch errors or CORS issues

2. **Check Network requests:**
   - Inspect → Network tab
   - Click "Submit Event"
   - Look for API requests and their status codes

3. **Verify API URL:**
   - In console, type: `process.env.REACT_APP_API_URL`
   - Should return `http://localhost:5000`

4. **Check local storage (optional):**
   - Application tab → Local Storage
   - No persistent storage in this app, so should be empty

---

## Performance Check

If the table is slow:

1. **Check how many events exist:**

   ```bash
   docker exec events_db psql -U postgres -d events_db \
     -c "SELECT COUNT(*) FROM events"
   ```

2. **Check index usage:**

   ```bash
   docker exec events_db psql -U postgres -d events_db \
     -c "\d events"
   ```

3. **Analyze query performance:**

   ```bash
   docker exec events_db psql -U postgres -d events_db \
     -c "EXPLAIN SELECT * FROM events ORDER BY created_at DESC LIMIT 10 OFFSET 0"
   ```

---

## Time Management

| Phase | Time | Key Milestone |
|-------|------|---------------|
| Setup | 5 min | Services running, no errors |
| Database | 5 min | Verified table exists |
| API Testing | 5 min | Found 500 errors |
| Bug Hunt | 15 min | Identified env var issue |
| Fix | 5 min | Rebuilt, verified endpoints work |
| Frontend | 5 min | Submitted event, appears in table |

**Total: 40 minutes** (with buffer)

---

## Pro Tips

- **Use tabs/panes:** Keep multiple terminal windows open (one for logs, one for commands)
- **Alias common commands:** `alias dcl='docker-compose logs'`
- **Use jq for JSON:** `curl http://localhost:5000/events | jq .total`
- **Screenshot before/after:** Document the bug and fix
- **Take notes:** Write down what you find for the explanation at the end

---

## When You're Stuck

1. **Take a breath** — This is solvable!
2. **Read the error message** — It often tells you what's wrong
3. **Check the logs** — `docker-compose logs <service>`
4. **Google the error** — Might give you a clue
5. **Ask for a hint** — It's okay to ask the evaluator for guidance
6. **Review the code** — The files are small and readable
7. **Move on** — If stuck > 10 min, skip ahead and verify other parts

---

## Final Checklist Before Wrapping Up

- [ ] Can you explain the bug?
- [ ] Can you explain the fix?
- [ ] Do you understand why it matters?
- [ ] Have you tested all endpoints?
- [ ] Have you verified the frontend works?
- [ ] Have you tested pagination?
- [ ] Can you think of improvements or next steps?

---

## What You've Built

You've just deployed and debugged a full-stack web application! This is a real-world scenario that demonstrates:

✅ Docker and containerization  
✅ Database design and queries  
✅ REST API design  
✅ React frontend development  
✅ Debugging and troubleshooting  
✅ Configuration management  
✅ End-to-end system thinking  

You should be proud of this work! 🎉
