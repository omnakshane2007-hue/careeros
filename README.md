# CareerOS — Agentic AI Career Guidance Counselor

## Overview

CareerOS is a production-quality hackathon prototype that acts as an **Agentic AI Career Counselor**. Unlike a simple chatbot, it uses a multi-agent pipeline that:

1. **Collects** your profile through intelligent, progressive questioning
2. **Analyzes** information sufficiency and detects conflicts
3. **Retrieves** relevant career paths from a local knowledge base (25 paths)
4. **Recommends** the top 3 careers with full explanations, skill gaps, and courses
5. **Refines** recommendations when you push back with natural language

The entire reasoning process is **visible in the UI** as a live agent execution trace.

---

## Architecture

```
Frontend (React + TypeScript)
    ↓ HTTP REST
Backend (FastAPI + Python)
    ↓
Orchestrator
    ├── Intake Agent      — extracts profile from conversation
    ├── Profile Analyzer  — decides proceed vs. follow-up
    ├── Career Matcher    — scores 25 career paths vs. profile
    ├── Skill Gap Agent   — identifies matched skills and gaps
    ├── Learning Agent    — selects budget/time-aware courses
    └── Refinement Agent  — processes pushback and re-ranks
    ↓
LLM Router
    ├── Gemini 2.5 Flash (primary)
    └── Groq llama-3.3-70b (fallback)
    ↓
career_paths.json (25 career paths, local knowledge base)
```

---

## Agent Workflow

```
User Message
    ↓
[INTAKE AGENT]
  Extract: interests, skills, background, education, budget, time, coding_preference
    ↓
[PROFILE ANALYSIS AGENT]
  Score profile completeness (0-100)
  Decision: proceed (score ≥ 55) OR ask follow-up
    ↓ (if proceed)
[CAREER MATCHING AGENT]
  Score all 25 careers against profile
  Rank by compatibility
    ↓
[SKILL GAP AGENT]
  For top 3: identify matched skills + skill gaps
    ↓
[LEARNING PATH AGENT]
  Select courses filtered by budget + time constraints
    ↓
[ORCHESTRATOR]
  Assemble final response with trace + recommendations
```

**Refinement path:**
```
User Feedback → [REFINEMENT AGENT] → Update profile constraints → Re-run Career Matching → Re-run Skill Gap → Re-run Learning → New Recommendations
```

---

## Project Structure

```
hackthon t/
├── backend/
│   ├── app/
│   │   ├── main.py            — FastAPI app entry
│   │   ├── config.py          — Settings (pydantic-settings)
│   │   ├── api/routes.py      — API endpoints
│   │   ├── agents/
│   │   │   ├── orchestrator.py    — Main coordinator
│   │   │   ├── intake_agent.py    — Profile extraction
│   │   │   ├── profile_agent.py   — Completeness analysis
│   │   │   ├── career_agent.py    — Career scoring
│   │   │   ├── skill_gap_agent.py — Skill analysis
│   │   │   ├── learning_agent.py  — Course selection
│   │   │   └── refinement_agent.py— Pushback processing
│   │   ├── services/
│   │   │   ├── gemini_service.py  — Gemini 2.5 Flash
│   │   │   ├── groq_service.py    — Groq llama-3.3-70b
│   │   │   └── llm_router.py      — Provider routing
│   │   ├── models/requests.py     — Pydantic schemas
│   │   └── knowledge/
│   │       └── career_paths.json  — 25 career paths KB
│   ├── requirements.txt
│   └── .env.example
│
└── frontend/
    ├── src/
    │   ├── App.tsx
    │   ├── components/
    │   │   ├── LandingPage.tsx      — Hero + features
    │   │   ├── ChatInterface.tsx    — Main split-panel layout
    │   │   ├── AgentTracePanel.tsx  — Live AI reasoning trace
    │   │   ├── MessageBubble.tsx    — Chat messages
    │   │   ├── RecommendationCard.tsx — Career cards
    │   │   ├── CareerDetailModal.tsx  — Full career view
    │   │   └── ScoreRing.tsx        — Animated compatibility ring
    │   ├── hooks/useCareerOS.ts     — Main state hook
    │   ├── api/client.ts            — Axios API client
    │   └── types/index.ts           — TypeScript types
    └── tailwind.config.js
```

---

## Installation

### Prerequisites
- Python 3.11+
- Node.js 18+
- Gemini API key (get at: https://aistudio.google.com)
- Groq API key (optional fallback, get at: https://console.groq.com)

### Backend Setup

```bash
cd backend

# Copy environment template
copy .env.example .env

# Edit .env with your keys
# GEMINI_API_KEY=your_gemini_key
# GROQ_API_KEY=your_groq_key

# Install dependencies
pip install -r requirements.txt

# Run backend
uvicorn app.main:app --reload --port 8000
```

### Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Run frontend
npm run dev
```

Open `http://localhost:5173`

---

## Environment Variables

```env
GEMINI_API_KEY=your_gemini_api_key_here
GROQ_API_KEY=your_groq_api_key_here
LLM_PROVIDER=gemini
ENABLE_GROQ_FALLBACK=true
```

---

## LLM Fallback Behavior

1. All requests attempt **Gemini 2.5 Flash** first
2. On quota limits, rate limiting, or 503 errors → **automatic fallback to Groq**
3. Provider switch is logged server-side, **not shown as an error** to the user
4. Response format is identical regardless of provider
5. If both fail → graceful error message returned

---

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/chat` | POST | Main conversation (intake → recommend) |
| `/api/refine` | POST | Refinement with updated preferences |
| `/api/careers` | GET | Full knowledge base |
| `/health` | GET | Health check |
| `/docs` | GET | Swagger UI |

---

## Sample Conversation

**User:** "I am a second-year CS student. I enjoy AI and problem-solving. I know basic Python and JavaScript. Limited budget, 10 hours/week."

**System trace:**
```
✓ Intake Agent     — 2 interests, 2 skills identified
✓ Profile Analyzer — Sufficient profile, proceeding
✓ Career Matcher   — Evaluated 25 paths, 7 relevant
✓ Skill Gap Agent  — Skills mapped for top 3
✓ Learning Agent   — Budget-aware courses selected
✓ Orchestrator     — Recommendations ready
```

**Top 3 Recommendations:**
1. AI/ML Engineer (92%)
2. Data Scientist (85%)
3. Software Developer (78%)

---

**Refinement:** "I don't want a coding-heavy career and need free options only."

**System trace:**
```
✓ Refinement Agent — Preference: low coding, free courses
✓ Career Matcher   — Re-ranked with coding penalty applied
✓ Skill Gap Agent  — Updated for new matches
✓ Learning Agent   — Free courses prioritized
✓ Orchestrator     — New recommendations ready
```

**Updated Top 3:**
1. UX Researcher (79%)
2. Business Analyst (74%)
3. Digital Marketing Specialist (71%)

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Frontend | React 18, TypeScript, Vite |
| Styling | Tailwind CSS v3 |
| Animation | Framer Motion |
| Icons | Lucide React |
| HTTP | Axios |
| Backend | FastAPI, Python 3.11+ |
| Validation | Pydantic v2 |
| Primary LLM | Google Gemini 2.5 Flash |
| Fallback LLM | Groq llama-3.3-70b-versatile |
| Knowledge Base | Local JSON (25 career paths) |
