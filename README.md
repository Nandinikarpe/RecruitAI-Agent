# 🤖 RecruitAI Pro

**AI-Powered Recruitment Automation Platform**

A full-stack recruitment platform that automates the entire hiring pipeline — from resume screening to interview evaluation — using Google Gemini AI and a multi-agent architecture.

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Frontend | Streamlit |
| Backend | FastAPI + Python |
| Database | Supabase (PostgreSQL) |
| AI | Google Gemini 1.5 Flash |
| Auth | Supabase Auth + JWT |
| Email | SMTP (Gmail/any provider) |
| Deploy | Docker + Docker Compose |

---

## Features

- **Multi-Agent AI System** — Resume parsing, candidate ranking, interview generation, email automation, analytics
- **Resume Management** — Upload PDF/DOCX, AI extracts skills, education, experience, certifications
- **Job Management** — Create and manage job postings with required skills and criteria
- **AI Candidate Ranking** — Match score (0-100) comparing resume vs job description
- **AI Interview System** — Generate HR, Technical, and Behavioral questions; evaluate answers
- **Email Automation** — AI-generated interview invitations, offer letters, rejections, follow-ups
- **Analytics Dashboard** — Hiring funnel, skill distribution, match scores, AI insights
- **Role-Based Access** — Admin, HR Manager, Recruiter roles

---

## Quick Start

### Prerequisites
- Python 3.11+
- Supabase account (free tier works)
- Google AI Studio API key (free)
- Gmail account (for SMTP)

### 1. Clone and configure

```bash
cd RecruitAI-Pro
cp .env.example .env
# Edit .env with your credentials
```

### 2. Set up Supabase

1. Create a project at [supabase.com](https://supabase.com)
2. Go to SQL Editor and run `supabase/schema.sql`
3. Copy your Project URL and keys to `.env`

### 3. Get Google Gemini API key

1. Go to [aistudio.google.com](https://aistudio.google.com)
2. Create an API key
3. Add to `.env` as `GOOGLE_API_KEY`

### 4. Run with Docker (recommended)

```bash
docker-compose up --build
```

- Frontend: http://localhost:8501
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs

### 5. Run locally (development)

**Backend:**
```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

**Frontend:**
```bash
cd frontend
pip install -r requirements.txt
streamlit run app.py
```

---

## Environment Variables

```env
# Supabase
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_ANON_KEY=your-anon-key
SUPABASE_SERVICE_ROLE_KEY=your-service-role-key

# Google Gemini
GOOGLE_API_KEY=your-gemini-api-key

# JWT
JWT_SECRET_KEY=your-secret-key
JWT_EXPIRE_MINUTES=1440

# SMTP (Gmail example)
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=your@gmail.com
SMTP_PASSWORD=your-app-password
```

> For Gmail SMTP: enable 2FA and generate an App Password at myaccount.google.com/apppasswords

---

## Project Structure

```
RecruitAI-Pro/
├── backend/
│   ├── main.py              # FastAPI app entry point
│   ├── routes/              # API route handlers
│   │   ├── auth.py
│   │   ├── candidates.py
│   │   ├── jobs.py
│   │   ├── ranking.py
│   │   ├── interviews.py
│   │   ├── emails.py
│   │   └── analytics.py
│   ├── agents/              # AI agents (Gemini-powered)
│   │   ├── base_agent.py
│   │   ├── resume_agent.py
│   │   ├── ranking_agent.py
│   │   ├── interview_agent.py
│   │   ├── email_agent.py
│   │   └── analytics_agent.py
│   ├── services/            # Business logic
│   │   ├── auth_service.py
│   │   ├── resume_service.py
│   │   └── email_service.py
│   ├── database/            # DB connection
│   ├── schemas/             # Pydantic models
│   └── requirements.txt
├── frontend/
│   ├── app.py               # Streamlit entry point
│   ├── pages/               # Dashboard pages
│   │   ├── dashboard.py
│   │   ├── candidates.py
│   │   ├── jobs.py
│   │   ├── resume_analysis.py
│   │   ├── rankings.py
│   │   ├── interviews.py
│   │   ├── emails_page.py
│   │   ├── analytics.py
│   │   └── settings.py
│   ├── components/          # Shared UI components
│   │   ├── auth.py
│   │   └── sidebar.py
│   └── requirements.txt
├── supabase/
│   └── schema.sql           # Full DB schema with RLS
├── docs/
│   ├── architecture.md
│   └── api.md
├── docker-compose.yml
├── .env.example
└── README.md
```

---

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | /auth/register | Register user |
| POST | /auth/login | Login, get JWT |
| POST | /candidate/upload | Upload & parse resume |
| GET | /candidate/list | List candidates |
| POST | /jobs/create | Create job posting |
| GET | /jobs/list | List jobs |
| POST | /rank | AI rank candidates for job |
| GET | /rank/{job_id} | Get stored rankings |
| POST | /interview/generate | Generate interview questions |
| POST | /interview/evaluate | Evaluate answers |
| POST | /emails/send | Send recruitment email |
| GET | /analytics | Get analytics + AI insights |

---

## Dashboard Pages

| Page | Description |
|------|-------------|
| Dashboard | KPI cards, hiring funnel, skill charts, AI insights |
| Candidates | List, filter, update status |
| Jobs | Create and manage job postings |
| Resume Analysis | Upload resume, view AI-parsed profile |
| Rankings | Run AI ranking, view scores |
| Interviews | Generate questions, submit answers, view evaluation |
| Emails | Send AI-generated emails, track history |
| Analytics | Full recruitment analytics with Plotly charts |
| Settings | Profile, system status, config check |

---

## Roles & Permissions

| Feature | Admin | HR Manager | Recruiter |
|---------|-------|-----------|-----------|
| All features | ✅ | ✅ | ✅ |
| User management | ✅ | ❌ | ❌ |
| Delete jobs | ✅ | ✅ | ❌ |

---

## License

MIT — free to use for portfolio and learning purposes.
