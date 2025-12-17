# Getting Started - Interview Exercise

Welcome! This is a 40-minute full-stack debugging exercise.

---

## 🎯 Exercise Overview

**Tech Stack:** React, Flask, PostgreSQL, Docker  
**Duration:** 40 minutes  
**Objective:** Deploy, verify, and debug a full-stack application

### What You'll Do

1. **Setup** (5 min) — Configure environment and start services
2. **Database** (5 min) — Verify schema and connectivity
3. **API Testing** (5 min) — Test endpoints and identify issues
4. **Main Work** (20 min) — Debug and fix any problems
5. **Verification** (5 min) — Test UI and end-to-end functionality

---

## 🚀 Quick Start

```bash
# 1. Configure environment
cp .env.example .env

# 2. Start all services
docker-compose up --build

# 3. Access the application
# Frontend: http://localhost:3000
# API: http://localhost:5000
# Database: localhost:5432

# 4. Follow the detailed instructions in CANDIDATE_INSTRUCTIONS.md
```

---

## 📚 Exercise Materials

### Main Guide

**[CANDIDATE_INSTRUCTIONS.md](CANDIDATE_INSTRUCTIONS.md)** — Complete step-by-step guide

This is your main resource. It contains:

- Part 1: Environment Setup
- Part 2: Database Verification
- Part 3: API Endpoint Testing
- Part 4: Debugging and Problem Solving
- Part 5: Fix Verification
- Part 6: Frontend Integration
- Part 7: Time Management Tips
- Part 8: Acceptance Criteria

### Reference Guide

**[QUICK_REFERENCE.md](QUICK_REFERENCE.md)** — Commands and troubleshooting

Use this when you need:

- Docker commands
- PostgreSQL/psql commands
- API testing with curl
- Debugging checklist
- Common error messages and solutions
- Performance tips

---

## ✅ Acceptance Criteria

By the end of the exercise, you should have:

- [ ] All services running (db, api, frontend)
- [ ] Database schema verified
- [ ] API endpoints returning correct responses
- [ ] Events can be submitted via the web form
- [ ] Submitted events appear in the table
- [ ] Pagination works correctly

---

## 💡 Tips

- **Read error messages carefully** — They often tell you exactly what's wrong
- **Check logs** — Use `docker-compose logs <service>` to see what's happening
- **Work systematically** — Verify each component before moving to the next
- **Time management** — Don't spend more than 10 minutes on any one issue
- **Ask for help** — Your interviewer can provide guidance if you're stuck

---

## 🆘 If You Get Stuck

1. Check [QUICK_REFERENCE.md](QUICK_REFERENCE.md) for commands
2. Review troubleshooting sections in CANDIDATE_INSTRUCTIONS.md
3. Check service logs: `docker-compose logs api`, `docker-compose logs db`
4. Ask your interviewer for a hint

---

## 🛠️ Technology Stack

| Component | Technology |
|-----------|-----------|
| Frontend | React 18.2 |
| Backend | Flask 2.3.3 |
| Database | PostgreSQL 15 |
| Containerization | Docker Compose |

---

**Ready to begin?** Open [CANDIDATE_INSTRUCTIONS.md](CANDIDATE_INSTRUCTIONS.md) and start the exercise!

Good luck! 🚀
