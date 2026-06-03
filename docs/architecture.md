# RecruitAI Pro - Architecture

## System Overview

```
┌─────────────────────────────────────────────────────────────┐
│                     RecruitAI Pro                           │
├──────────────────┬──────────────────┬───────────────────────┤
│   Streamlit UI   │   FastAPI Backend │   Supabase (DB+Auth)  │
│   (Port 8501)    │   (Port 8000)     │   (PostgreSQL)        │
└──────────────────┴──────────────────┴───────────────────────┘
                          │
              ┌───────────┴───────────┐
              │    AI Agent Layer     │
              │  (Google Gemini API)  │
              └───────────────────────┘
```

## Multi-Agent Architecture

```
RecruitAI Agent System
├── ResumeScreeningAgent     → Parse PDF/DOCX → Extract profile
├── CandidateRankingAgent    → Compare resume vs JD → Score 0-100
├── InterviewAgent           → Generate questions → Evaluate answers
├── EmailAutomationAgent     → Generate personalized emails
└── AnalyticsAgent           → Generate hiring insights
```

## Data Flow

```
1. Resume Upload
   User → Streamlit → FastAPI → ResumeScreeningAgent (Gemini)
                              → Supabase (candidates + resumes tables)

2. Candidate Ranking
   Recruiter → POST /rank → CandidateRankingAgent (Gemini)
                          → Supabase (candidate_scores table)

3. Interview Flow
   POST /interview/generate → InterviewAgent → questions stored
   POST /interview/evaluate → InterviewAgent → scores + recommendation

4. Email Automation
   POST /emails/send → EmailAutomationAgent → SMTP → emails table

5. Analytics
   GET /analytics → aggregate DB queries → AnalyticsAgent insights
```

## Database Schema

```
profiles          → User roles (admin/hr_manager/recruiter)
candidates        → Candidate profiles with AI-extracted data
resumes           → Raw + parsed resume data
jobs              → Job postings
candidate_scores  → AI ranking scores per candidate per job
interviews        → Questions, answers, evaluations
emails            → Email tracking
analytics_snapshots → Historical metrics
```

## Security

- JWT tokens (HS256, 24h expiry)
- Supabase Row Level Security on all tables
- bcrypt password hashing
- Role-based access control (admin > hr_manager > recruiter)
- Input validation via Pydantic schemas
- CORS restricted to known origins
