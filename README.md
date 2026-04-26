# SkillPilot — AI-Powered Skill Assessment & Personalized Learning Plan Agent

> Reads a job description + a candidate resume, runs a short adaptive
> interview only on the skills it's unsure about, and produces a
> personalized learning plan with curated free resources — with PDF / JSON
> export and a premium dark-first UI.

SkillPilot is a hybrid agent. It is **not** a keyword matcher:

- a **deterministic skill normalizer** (38-skill taxonomy, alias-aware,
  depth-signal aware) extracts evidence,
- a **lightweight embedding service** (NumPy-only, zero model downloads)
  ranks the best snippets and adjacent skills,
- an **LLM abstraction layer** (OpenAI / Groq / mock) writes the human
  rationales and grades interview answers,
- a small **orchestration state machine** keeps everything in sync
  between turns.

If no API key is configured the app runs in **demo mode** with realistic
deterministic output — no fake data, no mock placeholders in the UI.

---

## Demo (90s)

1. Open `http://localhost:3000`
2. Click **Try demo data** → an AI Engineer JD + a real-looking resume are loaded
3. Click **Run assessment** → the dashboard renders in <1s
4. Answer 1–2 of the adaptive questions — watch the skill bars and fit score update
5. Click **Build my learning plan** → 14-day plan with curated free links
6. Click **Export** → PDF & JSON downloads

---

## Architecture

```
┌────────────────────────────────────────────────────────────────────┐
│                         Next.js 14 (App Router)                    │
│  Landing │ Input │ Assess │ Results │ Plan │ Export                │
│  TS · Tailwind · shadcn/ui · Framer Motion · Zustand · Recharts    │
└────────────────────────────────────────────────────────────────────┘
                                │  HTTP (fetch)
                                ▼
┌────────────────────────────────────────────────────────────────────┐
│                            FastAPI                                 │
│  /api/health  /api/samples                                         │
│  /api/upload/resume     (PDF/TXT)                                  │
│  /api/assessments       (POST create)                              │
│  /api/assessments/answers   (submit interview answers)             │
│  /api/assessments/plan      (generate learning plan)               │
│  /api/assessments/{id}/export.{pdf,json}                           │
└────────────────────────────────────────────────────────────────────┘
                                │
        ┌───────────────────────┼────────────────────────┐
        ▼                       ▼                        ▼
  Normalizer +           Embeddings (NumPy        LLM abstraction
  taxonomy.json          hashed token + char      (openai | groq |
  (deterministic)        n-gram, L2-norm)         deterministic mock)
        │                       │                        │
        ▼                       ▼                        ▼
  Scoring engine        Best-match evidence       Interview question
  (proficiency,         + adjacent skill           generation,
   confidence,          ranking                    answer grading,
   evidence,                                       summary writing
   importance)
        ▼
  Orchestrator state machine  →  AssessmentSession
  parse → score → probe → summarise → planned
        ▼
  Learning plan generator (foundation → depth → application,
   adjacent skills, weekly milestones, free resources)
        ▼
  PDF (ReportLab) + JSON exports
```

### Why this shape?

- **Hybrid pipeline** keeps the system honest: every score has evidence
  and a deterministic floor. The LLM enriches but cannot invent skills.
- **Custom orchestrator** instead of LangGraph: 200 lines, easy to read,
  zero extra deps. We added the option to swap providers in `app/services/llm.py`.
- **NumPy hashed embeddings** instead of a 90 MB model download: keeps
  the demo runnable from a clean clone in <2 minutes. Drop in
  `sentence-transformers` later by replacing one method.
- **Local JSON taxonomy + resource catalog**: the data is the product —
  it should be reviewable in a PR.

---

## Repo layout

```
Skill-Pilot/
├── README.md
├── .gitignore
├── backend/
│   ├── main.py                    # FastAPI entry
│   ├── requirements.txt
│   ├── .env.example
│   ├── app/
│   │   ├── config.py              # Settings + provider auto-detection
│   │   ├── api/routes.py          # All HTTP endpoints
│   │   ├── models/schemas.py      # Pydantic v2 schemas (API contract)
│   │   ├── services/
│   │   │   ├── taxonomy.py        # Loads skills.json + resources.json
│   │   │   ├── normalizer.py      # Deterministic skill extraction
│   │   │   ├── embeddings.py      # NumPy hashed-token embeddings
│   │   │   ├── parser.py          # Resume/JD chunking + JD section detection
│   │   │   ├── scorer.py          # Proficiency / confidence / fit scoring
│   │   │   ├── interviewer.py     # Adaptive question gen + answer grading
│   │   │   ├── planner.py         # Learning plan generation
│   │   │   ├── summarizer.py      # Strengths / gaps / risks narrative
│   │   │   ├── llm.py             # OpenAI / Groq / mock client
│   │   │   └── orchestrator.py    # Session state machine + in-memory store
│   │   ├── data/
│   │   │   ├── skills.json        # 38-skill taxonomy with aliases & depth signals
│   │   │   ├── resources.json     # 46 curated free resources
│   │   │   └── samples.json       # 3 demo JD/resume pairs
│   │   └── utils/pdf.py           # ReportLab PDF rendering
│   └── tests/                     # 19 pytest cases (normalizer, scorer, planner, API)
└── frontend/
    ├── package.json
    ├── tsconfig.json
    ├── tailwind.config.ts
    ├── next.config.mjs
    ├── postcss.config.js
    ├── .env.example
    ├── app/
    │   ├── layout.tsx             # Dark-mode root + global styles
    │   ├── page.tsx               # Landing
    │   ├── input/page.tsx         # JD + resume + sample loader
    │   ├── assess/page.tsx        # Adaptive interview chat
    │   ├── results/page.tsx       # Dashboard (matrix + radar + categories)
    │   ├── plan/page.tsx          # 7/14/30-day timeline + curated resources
    │   ├── export/page.tsx        # PDF/JSON downloads + share copy
    │   └── globals.css
    ├── components/
    │   ├── ui/                    # Button, Card, Input, Textarea, Tabs,
    │   │                          # Select, Label, Progress, Badge, Separator
    │   ├── shared/                # Header, footer, ConfidenceRing, EmptyState,
    │   │                          # SectionHeading, Loading
    │   ├── landing/               # Hero, HowItWorks, SampleOutput
    │   ├── input/                 # InputForm
    │   ├── assessment/            # AssessmentClient, SkillPulse
    │   ├── results/               # ResultsClient, SkillMatrix, ScoreRadar,
    │   │                          # CategoryBreakdown
    │   ├── plan/                  # PlanClient
    │   └── export/                # ExportClient
    └── lib/
        ├── api.ts                 # Typed API client
        ├── store.ts               # Zustand session store (persisted)
        ├── types.ts               # API types mirrored from Pydantic
        └── utils.ts
```

---

## Run locally

### Prerequisites

- Python 3.11+
- Node.js 18.17+ (for Next.js 14)

### 1. Backend

```bash
cd backend
python3.11 -m venv .venv
source .venv/bin/activate            # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env                 # leave keys blank for demo mode
uvicorn main:app --reload --port 8000
```

API: <http://localhost:8000/docs>

### 2. Frontend

```bash
cd frontend
npm install
cp .env.example .env.local           # NEXT_PUBLIC_API_URL=http://localhost:8000
npm run dev
```

App: <http://localhost:3000>

### 3. Run the tests

```bash
cd backend && source .venv/bin/activate
pytest -q
```

19 tests covering skill normalization, scoring, plan generation, and the
end-to-end API contract (including PDF export).

---

## Demo mode (no API keys)

If you don't set `LLM_PROVIDER` to `openai`/`groq` (with a matching key),
SkillPilot automatically uses its **deterministic mock provider**. In
this mode:

- Skill scoring still works fully (it's deterministic by design).
- Interview questions are produced by the template engine.
- Answer grading uses the rubric heuristic (length, depth signals,
  keyword presence, "production / scale / trade-off" markers).
- Strength / gap / risk lists come from real numbers in the scorer, not
  generic placeholders.

The UI shows a **"Demo mode"** badge so it's always obvious which
pipeline produced the result.

---

## External services declaration

| Service       | Purpose                              | Required?           | Free tier |
| ------------- | ------------------------------------ | ------------------- | --------- |
| OpenAI        | Higher-quality interview questions, answer grading, narrative | Optional | Trial credits |
| Groq          | Same as above, OpenAI-compatible API | Optional            | Generous free tier |
| **None**      | Built-in mock provider                | Default             | —         |

There are **no other paid APIs** in the core demo — embeddings are
local NumPy, the resource catalog is local JSON, the vector index is an
in-memory dot product.

---

## Environment variables

### Backend (`backend/.env`)

| Variable                  | Default                                   | Notes                                               |
| ------------------------- | ----------------------------------------- | --------------------------------------------------- |
| `LLM_PROVIDER`            | `mock`                                    | `openai` \| `groq` \| `mock`                        |
| `OPENAI_API_KEY`          | _(empty)_                                 | Required if provider = `openai`                     |
| `OPENAI_MODEL`            | `gpt-4o-mini`                             |                                                     |
| `GROQ_API_KEY`            | _(empty)_                                 | Required if provider = `groq`                       |
| `GROQ_MODEL`              | `llama-3.1-70b-versatile`                 |                                                     |
| `SKILLPILOT_HOST`         | `0.0.0.0`                                 |                                                     |
| `SKILLPILOT_PORT`         | `8000`                                    |                                                     |
| `SKILLPILOT_CORS_ORIGINS` | `http://localhost:3000,http://127.0.0.1:3000` | Comma-separated                                |

If `LLM_PROVIDER` is set but the matching key is empty, the backend
**falls back to mock** and keeps running. You'll see the active
provider in `GET /api/health` and on every page in the UI.

### Frontend (`frontend/.env.local`)

| Variable               | Default                  |
| ---------------------- | ------------------------ |
| `NEXT_PUBLIC_API_URL`  | `http://localhost:8000`  |

---

## Sample inputs / outputs

### Sample input (built-in: "AI Engineer (RAG)")

```text
JD: We are hiring an AI Engineer to design and ship production-grade LLM features.
You will build retrieval-augmented generation (RAG) systems on top of our knowledge
base, design evals, and integrate with our Python backend. Requirements: strong
Python, hands-on experience with LLM APIs (OpenAI/Anthropic), embeddings and vector
databases (FAISS/Pinecone/Qdrant), prompt engineering, FastAPI, basic MLOps (Docker,
CI/CD), and comfort writing tests. Nice to have: LangChain/LangGraph, observability
for LLMs, fine-tuning experience, AWS or GCP.

Resume: Aanya Sharma — Software Engineer (3 years)
- Acme Analytics (2022 — present): Built internal search over 200k support tickets
  using Python, FastAPI and Postgres. Implemented an embeddings-based semantic
  search prototype with sentence-transformers and a NumPy ANN index ...
```

### Sample output (truncated demo-mode response)

```jsonc
{
  "session": {
    "id": "53f006b4-…",
    "summary": {
      "overall_score": 56.4,
      "fit_score": 51.8,
      "headline": "Promising fit for AI Engineer with focused upskilling",
      "narrative": "Overall proficiency sits at 56/100 with a fit score of 52/100…",
      "strengths": [
        "Python — proficiency 60%, confidence 55%",
        "FastAPI — proficiency 55%, confidence 50%"
      ],
      "gaps": [
        "Vector Databases — only 0% proficiency for a required skill",
        "MLOps — only 0% proficiency for a preferred skill"
      ],
      "risks": [
        "Confidence is only 30% on Vector Databases — needs verification"
      ]
    },
    "skills": [ /* 19 typed entries with evidence + rationale */ ],
    "questions": [
      {
        "skill_name": "Vector Databases",
        "question": "Walk me through a real situation where you used Vector Databases in production…",
        "rationale": "Confidence is 30% and the role treats this as required — clarifying it sharpens the assessment."
      }
    ]
  }
}
```

---

## API reference (selected)

| Method | Path | Body | Returns |
| --- | --- | --- | --- |
| GET  | `/api/health` | — | `{provider, demo_mode, skill_count, resource_count}` |
| GET  | `/api/samples` | — | Built-in sample JD/resume pairs |
| POST | `/api/upload/resume` | `multipart` PDF/TXT | Extracted text |
| POST | `/api/assessments` | `{job_description, resume, experience_level, target_role?}` | Session + first questions |
| POST | `/api/assessments/answers` | `{session_id, answers: [{question_id, answer}]}` | Updated session + next questions |
| POST | `/api/assessments/plan` | `{session_id, horizon_days, weekly_hours_target}` | LearningPlan |
| GET  | `/api/assessments/{id}/export.json` | — | Full session as JSON |
| GET  | `/api/assessments/{id}/export.pdf` | — | Polished multi-page PDF |

Full OpenAPI schema at `/docs`.

---

## Deployment notes

- **Backend** — any container/VM with Python 3.11+. Stateless except
  for the in-memory session store; for multi-replica deployments swap
  `SessionStore` for Redis (one method to change).
- **Frontend** — built with `next build` → static + edge-ready. Set
  `NEXT_PUBLIC_API_URL` at build time to point at your deployed
  backend. Works out of the box on Vercel.
- **CORS** — set `SKILLPILOT_CORS_ORIGINS` to your deployed frontend
  origin(s).
- **PDF export** — uses ReportLab (pure Python). No extra system deps.

---

## Code-quality highlights

- **TypeScript strict mode** across the frontend, no `any` in the app
  surface — types are mirrored from the Pydantic schemas.
- **Pydantic v2** schemas double as the API contract.
- **Tests** — `pytest` covers the deterministic core: skill
  normalization (aliases, depth signals, recency), scoring (evidence
  effects, interview rescoring, fit/overall ranges), plan generation
  (gaps first, adjacent skills, free resources, horizon), API
  lifecycle (create → answer → plan → JSON + PDF).
- **No fake data in the main flow** — fixtures are explicit
  (`samples.json`) and the UI labels Demo mode whenever it's active.
- **Loading + empty states** in every client view (`Loading`,
  `EmptyState` shared components).
- **Graceful degradation** — invalid LLM JSON, missing keys, network
  errors all fall back to deterministic output.

---

## What I'd do next (post-hackathon)

- Replace the hashed-token embeddings with `sentence-transformers`
  (`all-MiniLM-L6-v2`) gated behind a feature flag.
- Plug a real vector store (FAISS or Qdrant) for the resource catalog
  and per-resume bullet retrieval.
- Persist sessions in SQLite + add per-user auth.
- Add eval harness: golden JD/resume pairs with expected gap lists.
- Streaming question generation via SSE for the chat panel.

---

## License

MIT — built for a hackathon. Use it, fork it, ship it.
