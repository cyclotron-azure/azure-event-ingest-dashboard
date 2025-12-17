# Interviewer Materials

This folder contains evaluation guides and reference materials for interviewers conducting the Azure Event Ingestion Dashboard exercise.

---

## 📚 Essential Documents

### 1. [EVALUATOR_GUIDE.md](EVALUATOR_GUIDE.md) — Scoring & Criteria

Complete evaluation rubric with:

- Assessment criteria for each phase
- Red flags and strong signals
- Scoring guide (Excellent/Good/Acceptable/Poor)
- Interview follow-up questions
- Time management guidance

### 2. [BUG_SUMMARY.md](BUG_SUMMARY.md) — Bug Details

Intentional bug reference:

- Bug description and symptoms
- Root cause analysis
- Multiple fix options
- Expected candidate behavior
- Testing instructions

### 3. [REFERENCE.md](REFERENCE.md) — Project Reference

Complete project documentation:

- Project structure and file descriptions
- What has been built
- Key design decisions
- Interview experience flow
- Quick navigation guide

---

## 🎯 The Intentional Bug

**Location:** `api/db.py` line 18

**Issue:** Environment variable mismatch

- Code uses: `POSTGRES_HOST` (non-standard)
- Standard: `PGHOST` (PostgreSQL convention)
- Result: Connection failures, 500 errors

**Symptoms:**

- `/health` endpoint works ✅
- `/events` and `/ingest` return 500 errors ❌
- Logs show "database connection failed"

**Expected Fix Time:** 10-15 minutes

---

## 📖 Reading Path for Evaluators

### Before the Interview (30 minutes)

1. **[EVALUATOR_GUIDE.md](EVALUATOR_GUIDE.md)** (20 min)
   - Understand evaluation criteria
   - Review scoring rubric
   - Prepare follow-up questions

2. **[BUG_SUMMARY.md](BUG_SUMMARY.md)** (10 min)
   - Understand the bug
   - Know the fix options
   - Review testing approach

3. **Optional:** [REFERENCE.md](REFERENCE.md) for project details

### During the Interview

Keep these handy:

- **[BUG_SUMMARY.md](BUG_SUMMARY.md)** — To verify their findings
- **[EVALUATOR_GUIDE.md](EVALUATOR_GUIDE.md)** — For scoring notes
- Candidate's **[QUICK_REFERENCE.md](../candidate/QUICK_REFERENCE.md)** — To verify commands

### After the Interview

1. Score using rubric in [EVALUATOR_GUIDE.md](EVALUATOR_GUIDE.md)
2. Ask follow-up questions
3. Provide constructive feedback

---

## ✅ Pre-Interview Checklist

- [ ] Review [EVALUATOR_GUIDE.md](EVALUATOR_GUIDE.md)
- [ ] Understand bug from [BUG_SUMMARY.md](BUG_SUMMARY.md)
- [ ] Test locally: `docker-compose up --build`
- [ ] Verify bug manifests (500 errors)
- [ ] Have candidate materials ready
- [ ] Prepare timer (40 minutes)
- [ ] Review follow-up questions

---

## 🎓 What to Look For

### Excellent Candidates

✅ Systematic debugging approach  
✅ Reads logs and error messages carefully  
✅ Identifies root cause quickly  
✅ Explains findings clearly  
✅ Verifies fix thoroughly  
✅ Finishes with time to spare  

### Red Flags

❌ Random trial-and-error without reading logs  
❌ Can't explain what they're doing  
❌ Gives up easily  
❌ Doesn't verify their fix  
❌ Poor time management  
❌ Can't articulate the bug  

---

## 📞 Support During Interview

### If Candidate Gets Stuck (>10 minutes)

**Gentle Hints:**

1. "Have you checked the API logs?"
2. "Compare the environment variables"
3. "What naming convention does PostgreSQL typically use?"

**Stronger Hints (>15 minutes):**

1. "Look at line 18 in api/db.py"
2. "Check if the environment variable names match"

### When to Intervene

- After 15 minutes with no progress
- If they're going down a completely wrong path
- If they ask for help

---

## 📊 Expected Timeline

| Phase | Time | Milestone |
|-------|------|-----------|
| Setup | 5 min | Services running |
| Database | 5 min | Schema verified |
| API Testing | 5 min | Bug discovered |
| Bug Hunting | 15 min | Root cause found |
| Fix | 5 min | Services restored |
| Frontend | 5 min | End-to-end verified |
| **TOTAL** | **40 min** | **Exercise complete** |

---

## 🗂️ Quick Navigation

### This Folder

- [EVALUATOR_GUIDE.md](EVALUATOR_GUIDE.md) — Scoring rubric
- [BUG_SUMMARY.md](BUG_SUMMARY.md) — Bug reference
- [REFERENCE.md](REFERENCE.md) — Complete project reference

### Candidate Materials

- [../candidate/README.md](../candidate/README.md) — Getting started
- [../candidate/CANDIDATE_INSTRUCTIONS.md](../candidate/CANDIDATE_INSTRUCTIONS.md) — Exercise guide
- [../candidate/QUICK_REFERENCE.md](../candidate/QUICK_REFERENCE.md) — Commands

### Root

- [../README.md](../README.md) — Quick start

---

**Ready to evaluate? Start with [EVALUATOR_GUIDE.md](EVALUATOR_GUIDE.md)** 🚀
