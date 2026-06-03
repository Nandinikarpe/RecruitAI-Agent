# RecruitAI Pro - API Documentation

Base URL: `http://localhost:8000`
Interactive docs: `http://localhost:8000/docs`

## Authentication

All endpoints (except `/auth/*`) require:
```
Authorization: Bearer <jwt_token>
```

---

## Auth Endpoints

### POST /auth/register
Register a new user.
```json
{
  "email": "user@company.com",
  "password": "securepassword",
  "full_name": "Jane Smith",
  "role": "recruiter"
}
```
Roles: `admin` | `hr_manager` | `recruiter`

### POST /auth/login
Login and receive JWT token.
```json
{ "email": "user@company.com", "password": "securepassword" }
```
Response:
```json
{
  "access_token": "eyJ...",
  "token_type": "bearer",
  "user_id": "uuid",
  "email": "user@company.com",
  "role": "recruiter"
}
```

---

## Candidate Endpoints

### POST /candidate/upload
Upload resume (multipart/form-data).
- `file`: PDF, DOCX, or TXT file
- `candidate_name` (optional): override parsed name
- `candidate_email` (optional): override parsed email

### GET /candidate/list
List all candidates. Query params: `status`

### GET /candidate/{id}
Get candidate details.

### PATCH /candidate/{id}/status
Update candidate status. Query param: `status` (active|hired|rejected|inactive)

---

## Job Endpoints

### POST /jobs/create
```json
{
  "title": "Senior Python Developer",
  "department": "Engineering",
  "skills_required": ["Python", "FastAPI", "PostgreSQL"],
  "experience_required": "3-5 years",
  "location": "Remote",
  "salary_range": "$80k-$120k",
  "description": "...",
  "status": "open"
}
```

### GET /jobs/list
Query params: `status`, `department`

### GET /jobs/{id}
### PUT /jobs/{id}
### DELETE /jobs/{id}

---

## Ranking Endpoints

### POST /rank
```json
{ "job_id": "uuid", "candidate_ids": ["uuid1", "uuid2"] }
```
`candidate_ids` is optional — omit to rank all active candidates.

### GET /rank/{job_id}
Get stored rankings for a job.

---

## Interview Endpoints

### POST /interview/generate
```json
{
  "candidate_id": "uuid",
  "job_id": "uuid",
  "round_type": "technical",
  "difficulty": "medium",
  "num_questions": 5
}
```
`round_type`: `hr` | `technical` | `behavioral`

### POST /interview/evaluate
```json
{
  "interview_id": "uuid",
  "answers": [
    { "question_index": 0, "answer": "My answer here..." }
  ]
}
```

### GET /interview/list
Query params: `candidate_id`, `job_id`, `status`

### GET /interview/{id}

---

## Email Endpoints

### POST /emails/send
```json
{
  "candidate_id": "uuid",
  "email_type": "interview_invitation",
  "job_id": "uuid",
  "extra_data": {
    "interview_datetime": "Monday June 10 at 2PM",
    "round_type": "Technical Round"
  }
}
```
`email_type`: `interview_invitation` | `offer_letter` | `rejection` | `follow_up`

### GET /emails/list
Query params: `candidate_id`, `email_type`

---

## Analytics Endpoints

### GET /analytics
Returns full recruitment analytics including AI insights, funnel data, skill distribution, score distribution, and email stats.
