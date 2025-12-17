# Azure Event Ingest Dashboard

A minimal full-stack application for ingesting and viewing event data. Built with React (frontend), Flask (API), and PostgreSQL (database).

## Quick Start

### 1. Clone and Configure

```bash
cp .env.example .env
# Edit .env if needed (defaults should work locally)
```

### 2. Start Services

```bash
docker-compose up --build
```

Services will be available at:

- **Frontend:** <http://localhost:3000>
- **API:** <http://localhost:5000>
- **Database:** localhost:5432

### 3. Verify

- Open <http://localhost:3000> in your browser
- You should see an "Ingest Form" and an empty "Events" table
- API health check: `curl http://localhost:5000/events`

## Usage

### Ingest an Event

1. Fill in the form:
   - **Source:** e.g., `mobile_app`
   - **Event Type:** e.g., `user_login`
   - **Payload:** Valid JSON, e.g., `{"user_id": 123, "timestamp": 1234567890}`
2. Click **Submit**
3. Event should appear in the table below

### View Events

- Table shows `Source`, `Event Type`, and `Created At` columns
- Use pagination controls to navigate (10 events per page)

## Troubleshooting

### API Returns 500

- Check logs: `docker-compose logs api`
- Verify database connectivity: `docker-compose logs db`
- Ensure all env vars are set correctly (see `.env.example`)

### Events Table Is Empty

- Verify the `events` table was created: `docker exec events_db psql -U postgres -d events_db -c "\dt"`
- Check API logs for insert errors

### React Won't Connect to API

- Ensure API is running: `curl http://localhost:5000/events`
- Check browser console for CORS errors

## Project Structure

```
.
├── docker-compose.yml      # Service orchestration
├── .env.example            # Environment variable template
├── README.md               # This file
├── frontend/               # React app
│   ├── src/
│   │   ├── App.jsx         # Main app component
│   │   ├── api.js          # API helper functions
│   │   └── components/
│   │       ├── IngestForm.jsx
│   │       └── EventsTable.jsx
│   ├── package.json
│   └── Dockerfile
├── api/                    # Flask API
│   ├── app.py             # Flask app and routes
│   ├── db.py              # Database connection
│   ├── models.py          # Database operations
│   ├── requirements.txt
│   └── Dockerfile
└── db/                    # PostgreSQL initialization
    └── init.sql           # Schema definition
```

## Acceptance Criteria

- [x] All services start successfully with `docker-compose up`
- [x] React frontend is reachable at <http://localhost:3000>
- [x] Form submission inserts an event into the database
- [x] Submitted events appear in the events table
- [x] Pagination works correctly and shows correct totals

## Additional Resources

### For Candidates

- **[Getting Started Guide](candidate/README.md)** — Overview, quick start, and acceptance criteria
- **[Step-by-Step Instructions](candidate/CANDIDATE_INSTRUCTIONS.md)** — Complete 40-minute exercise guide
- **[Quick Reference](candidate/QUICK_REFERENCE.md)** — Commands and troubleshooting

### For Interviewers

- **[Evaluation Guide](interviewer/EVALUATOR_GUIDE.md)** — Scoring rubric and assessment criteria
- **[Bug Reference](interviewer/BUG_SUMMARY.md)** — Details about the intentional bug
- **[Project Reference](interviewer/REFERENCE.md)** — Complete project documentation

### Documentation Structure

```
├── README.md                           # This file - Quick start
├── candidate/                          # Materials for candidates
│   ├── README.md                       # Getting started
│   ├── CANDIDATE_INSTRUCTIONS.md       # Exercise guide
│   └── QUICK_REFERENCE.md              # Commands reference
└── interviewer/                        # Materials for evaluators
    ├── README.md                       # Evaluator navigation
    ├── EVALUATOR_GUIDE.md              # Scoring rubric
    ├── BUG_SUMMARY.md                  # Bug details
    └── REFERENCE.md                    # Project reference
```
