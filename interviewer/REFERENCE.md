# Interview Exercise - Complete Reference Guide

This document consolidates project structure, deployment details, and navigation information for evaluators.

---

## 📂 Project Structure

### Directory Layout

```
azure-event-ingest-dashboard/
├── docker-compose.yml              # Service orchestration (db, api, frontend)
├── .env.example                    # Environment variable template
├── README.md                        # Quick start guide
│
├── candidate/                      # Candidate materials
│   ├── README.md                   # Getting started
│   ├── CANDIDATE_INSTRUCTIONS.md   # Step-by-step exercise guide
│   └── QUICK_REFERENCE.md          # Commands & troubleshooting
│
├── interviewer/                    # Interviewer materials
│   ├── README.md                   # Navigation
│   ├── EVALUATOR_GUIDE.md          # Scoring rubric
│   ├── BUG_SUMMARY.md              # Bug details
│   └── REFERENCE.md                # This file
│
├── frontend/                       # React application
│   ├── Dockerfile                  # React development container
│   ├── package.json                # Node.js dependencies
│   ├── public/
│   │   └── index.html              # HTML entry point
│   └── src/
│       ├── App.jsx                 # Main app component
│       ├── App.css                 # Application styles
│       ├── api.js                  # API fetch helpers
│       ├── index.jsx               # React entry point
│       └── components/
│           ├── IngestForm.jsx      # Event submission form
│           ├── IngestForm.css      # Form styles
│           ├── EventsTable.jsx     # Paginated events display
│           └── EventsTable.css     # Table styles
│
├── api/                            # Flask REST API
│   ├── Dockerfile                  # Python Flask container
│   ├── requirements.txt            # Python dependencies
│   ├── app.py                      # Flask routes
│   ├── db.py                       # Database connection [CONTAINS BUG]
│   └── models.py                   # Database queries
│
└── db/                             # PostgreSQL database
    └── init.sql                    # Schema definition
```

---

## 📄 File Descriptions

### Root Files

**docker-compose.yml** (35 lines)

- Defines three services: **db** (PostgreSQL), **api** (Flask), **frontend** (React)
- Mounts database init script: `./db/init.sql`
- Exposes ports: 5432 (db), 5000 (api), 3000 (frontend)
- Includes health check for the database
- **Contains part of the intentional bug:** Uses POSTGRES_* env var names

**.env.example** (8 lines)

- Template for environment variables
- Shows PostgreSQL standard naming: PGUSER, PGPASSWORD, PGHOST, PGPORT, PGDATABASE
- Copy to `.env` and modify for local development

**README.md** (70 lines)

- Quick start instructions
- Service URLs and ports
- Troubleshooting section
- Entry point for the project

### Frontend Files

**frontend/Dockerfile** (12 lines)

- Node 18-alpine base image
- Installs dependencies and runs development server
- Exposes port 3000

**frontend/package.json** (20 lines)

- React 18.2, React DOM, React Scripts
- npm scripts: start, build, test

**frontend/src/App.jsx** (60 lines)

- Main React component
- Manages state: events, page, loading, error
- Fetches events on page change
- Renders IngestForm and EventsTable

**frontend/src/api.js** (50 lines)

- `ingestEvent()`: POST /ingest
- `fetchEvents()`: GET /events?page=&size=
- Error handling and JSON parsing

**frontend/src/components/IngestForm.jsx** (100 lines)

- Form with three fields: source, event_type, payload
- Handles form state and submission
- Validation for required fields and JSON payload

**frontend/src/components/EventsTable.jsx** (80 lines)

- Displays paginated table of events
- Columns: ID, Source, Event Type, Created At
- Pagination controls

### API Files

**api/Dockerfile** (18 lines)

- Python 3.11 slim base image
- Installs PostgreSQL client tools
- Runs Flask app on port 5000

**api/requirements.txt** (4 lines)

- Flask 2.3.3
- flask-cors 4.0.0
- psycopg2-binary 2.9.7
- python-dotenv 1.0.0

**api/app.py** (160 lines)

- Flask app with CORS enabled
- Routes:
  - `GET /health` — health check
  - `POST /ingest` — insert event
  - `GET /events` — get paginated events
- Error handlers (404, 500)

**api/db.py** (90 lines)

- Database connection pool setup
- **INTENTIONAL BUG:** Uses POSTGRES_HOST, POSTGRES_PORT instead of PGHOST, PGPORT
- `get_connection()`, `close_connection()`, `execute_query()`

**api/models.py** (110 lines)

- `insert_event()` — INSERT and return with id
- `get_events()` — SELECT with LIMIT/OFFSET
- `get_events_count()` — SELECT COUNT(*)
- JSON serialization for payload

### Database Files

**db/init.sql** (25 lines)

- Creates `events` table
- Columns: id, source, event_type, payload (JSONB), created_at
- Indexes on created_at, source, event_type

---

## 🎯 What Has Been Built

### Frontend (React)

✅ Ingest Form: Submit events with source, event_type, and JSON payload  
✅ Events Table: Display events with pagination (10 per page)  
✅ Error Handling: Show fetch errors and validation messages  
✅ Loading States: Indicate when data is being retrieved  
✅ Responsive Design: Works on desktop and mobile  

### Backend (Flask)

✅ POST /ingest: Accept and insert events  
✅ GET /events: Return paginated events with total count  
✅ GET /health: Health check endpoint  
✅ CORS Enabled: Allow React frontend to call from different port  
✅ Error Handling: Comprehensive error responses  
✅ Connection Pooling: Efficient database resource management  

### Database (PostgreSQL)

✅ events table: Stores source, event_type, payload, created_at  
✅ Indexes: Optimize queries on created_at, source, event_type  
✅ Auto-initialization: Schema created on container start  
✅ Health Checks: Ensures database is ready before API starts  

### DevOps & Configuration

✅ Docker Compose: Orchestrates all three services  
✅ Environment Config: .env.example template  
✅ Port Isolation: db (5432), api (5000), frontend (3000)  
✅ Health Checks: Database readiness probe  
✅ Volume Mounting: Database persistence and code hot-reload  

---

## 🐛 The Intentional Bug

**Location:** [api/db.py](../api/db.py) line 18

**Issue:** Environment variable name mismatch

```python
# In docker-compose.yml:
environment:
  - POSTGRES_HOST=db
  - POSTGRES_PORT=5432

# In api/db.py (line 18):
host = os.getenv("POSTGRES_HOST", "localhost")  # ❌ BUG
# Should be:
host = os.getenv("PGHOST", "localhost")  # ✅ Correct
```

**What Candidate Will Experience:**

1. Services start but `/events` and `/ingest` return 500 errors
2. `/health` works fine (doesn't touch database)
3. Logs show "database connection failed"
4. Frontend shows fetch error state

**Expected Time to Find & Fix:** 10–15 minutes

---

## 🔑 Key Design Decisions

### Frontend

- **No build step:** Uses React Scripts for development mode
- **Minimal components:** IngestForm and EventsTable
- **Client-side state:** useState for events, pagination, loading
- **Error handling:** Display errors to user, log to console

### API

- **Connection pooling:** Efficient database resource management
- **Pagination:** Query parameters (page, size)
- **CORS enabled:** Allows React frontend to call from different origin
- **Simple validation:** Check required fields, parse JSON payload
- **Comprehensive logging:** Helps with debugging

### Database

- **JSONB payload:** Flexible event data structure
- **Indexes:** Optimize sorting by created_at and filtering
- **Timestamps:** Automatic creation time with timezone support
- **Auto-increment ID:** Simple primary key generation

---

## 📊 Technology Stack

| Component | Technology | Rationale |
|-----------|-----------|-----------|
| Frontend | React 18 | Modern, component-based, familiar |
| Styling | CSS | Lightweight, no dependencies |
| Backend | Flask | Lightweight, simple, good for interviews |
| Database | PostgreSQL | Production-ready, JSON support |
| Container | Docker Compose | Local development equivalent |
| Package Manager | npm (node), pip (python) | Standard for each ecosystem |

---

## 📚 Documentation Organization

### For Candidates

**candidate/README.md** — Getting Started

- Quick overview
- Technology stack
- Quick start commands
- Time budget
- Acceptance criteria

**candidate/CANDIDATE_INSTRUCTIONS.md** — Main Exercise

- Part 1: Environment Setup
- Part 2: Database Verification
- Part 3: API Endpoint Testing
- Part 4: Debugging and Problem Solving
- Part 5: Fix Verification
- Part 6: Frontend Integration
- Part 7: Time Management Tips
- Part 8: Acceptance Criteria

**candidate/QUICK_REFERENCE.md** — Commands & Troubleshooting

- Docker commands
- PostgreSQL commands
- API testing with curl
- Debugging checklist
- Common errors and solutions

### For Interviewers

**interviewer/README.md** — Navigation

- Quick access to all interviewer materials
- Bug summary
- Evaluation checklist

**interviewer/EVALUATOR_GUIDE.md** — Scoring & Criteria

- Evaluation criteria for each section
- Red flags vs. strong signals
- Scoring guide (Excellent/Good/Acceptable/Poor)
- Interview follow-up questions

**interviewer/BUG_SUMMARY.md** — Bug Details

- Detailed bug description
- Root cause analysis
- Multiple fix options
- Testing instructions

**interviewer/REFERENCE.md** — This File

- Project structure
- File descriptions
- Deployment details
- Navigation guide

---

## 🎓 Interview Experience Flow

1. **Candidate reads README** (2 min)
   - Quick overview and quick start

2. **Candidate runs docker-compose up** (5 min)
   - Services start; React loads; API endpoints fail with 500

3. **Candidate tests endpoints** (5 min)
   - Discovers /health works, /events and /ingest fail
   - Checks logs

4. **Candidate debugs** (10–15 min)
   - Compares docker-compose.yml vs. api/db.py
   - Identifies env var mismatch
   - Decides on fix approach

5. **Candidate applies fix** (3–5 min)
   - Modifies db.py or docker-compose.yml
   - Rebuilds/restarts service

6. **Candidate verifies** (3–5 min)
   - Tests endpoints with curl
   - Confirms no more 500 errors

7. **Candidate tests frontend** (5 min)
   - Opens React app
   - Submits an event
   - Verifies event appears in table
   - Tests pagination

8. **Wrap-up** (2–3 min)
   - Candidate explains what they found and fixed
   - Evaluator asks follow-up questions

---

## 📈 File Size & Complexity Summary

| File | Lines | Complexity | Key Skill |
|------|-------|-----------|-----------|
| docker-compose.yml | 35 | Low | Docker |
| .env.example | 8 | Low | Configuration |
| App.jsx | 60 | Low | React State |
| api.js | 50 | Low | Fetch API |
| IngestForm.jsx | 100 | Medium | React Forms |
| EventsTable.jsx | 80 | Medium | React Patterns |
| app.py | 160 | Medium | Flask Routes |
| db.py | 90 | Medium | Database Pools |
| models.py | 110 | Medium | SQL & JSON |
| init.sql | 25 | Low | SQL Schema |

**Total:** ~900 lines of code

---

## 🧪 Testing the Complete System

```bash
# 1. Start services
docker-compose up --build

# 2. Verify database
docker exec events_db psql -U postgres -d events_db -c "\dt"

# 3. Test health endpoint
curl http://localhost:5000/health

# 4. After bug fix, test ingest
curl -X POST http://localhost:5000/ingest \
  -H "Content-Type: application/json" \
  -d '{"source":"test","event_type":"login","payload":{"user":1}}'

# 5. Test pagination
curl "http://localhost:5000/events?page=1&size=10"

# 6. Open frontend
open http://localhost:3000

# 7. Cleanup
docker-compose down
docker volume rm azure-event-ingest-dashboard_postgres_data
```

---

## 📋 Key Metrics

| Aspect | Details |
|--------|---------|
| **Total Files** | 25 files |
| **Code Lines** | ~900 lines |
| **Documentation** | ~2000 lines |
| **Time to Complete** | 40 minutes |
| **Difficulty** | Mid-level (Senior Data Engineer) |
| **Tech Stack** | React, Flask, PostgreSQL, Docker |

---

## 🎯 What Candidates Will Learn

1. **System Architecture**
   - Multi-service deployments
   - Service dependencies and health checks
   - Configuration management

2. **Database Development**
   - Schema design with indexes
   - Pagination implementation
   - JSONB for flexible data

3. **API Development**
   - RESTful endpoint design
   - Request validation
   - Error handling patterns
   - CORS configuration

4. **Frontend Development**
   - React component lifecycle
   - State management with hooks
   - API integration
   - Error/loading state UX

5. **Debugging & Troubleshooting**
   - Reading logs effectively
   - Systematic problem isolation
   - Configuration verification
   - End-to-end testing

6. **Cloud & DevOps**
   - Docker containers and composition
   - Environment variable management
   - Port binding and networking
   - Service health monitoring

---

## 🔄 Future Enhancements (Optional)

For future iterations:

- **Add authentication:** Implement JWT tokens in Flask
- **Add validation:** Use Marshmallow or Pydantic
- **Add tests:** Pytest for API, Jest for React
- **Add monitoring:** Application Insights or OpenTelemetry
- **Add caching:** Redis for event lookups
- **Scale to Azure:** Replace docker-compose with Terraform/Bicep

---

## 📖 Quick Navigation

| Need | Go To |
|------|-------|
| Scoring rubric | [EVALUATOR_GUIDE.md](EVALUATOR_GUIDE.md) |
| Bug details | [BUG_SUMMARY.md](BUG_SUMMARY.md) |
| Candidate guide | [../candidate/CANDIDATE_INSTRUCTIONS.md](../candidate/CANDIDATE_INSTRUCTIONS.md) |
| Commands reference | [../candidate/QUICK_REFERENCE.md](../candidate/QUICK_REFERENCE.md) |
| Quick start | [../README.md](../README.md) |

---

## ✅ Exercise Administrator Checklist

**Before the Interview:**

- [ ] Ensure Docker is installed on candidate's machine
- [ ] Verify ports are available (3000, 5000, 5432)
- [ ] Review [EVALUATOR_GUIDE.md](EVALUATOR_GUIDE.md)
- [ ] Have [BUG_SUMMARY.md](BUG_SUMMARY.md) handy for reference
- [ ] Prepare timer (40 minutes)

**During the Interview:**

- [ ] Start the timer
- [ ] Observe the process (not just the outcome)
- [ ] Take notes on their approach
- [ ] Allow some stumbling
- [ ] Offer hints only after 10+ minutes of struggle

**After the Interview:**

- [ ] Ask follow-up questions from EVALUATOR_GUIDE.md
- [ ] Discuss their debugging approach
- [ ] Explore cloud deployment scenarios
- [ ] Give constructive feedback
- [ ] Rate using the scoring guide

---

**This exercise is complete and ready for immediate use in interviews.** ✅
