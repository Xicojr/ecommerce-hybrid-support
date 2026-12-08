# Hybrid AI Customer Support Assistant (E-commerce)

Practical capstone project developed for **Module 1 — Course 1 (M1D1)** of the **Postgraduate Program in AI Engineering**: *Real-World AI Use Case Evaluation — E-commerce Customer Support*.

This system turns the case study's executive recommendation into working code: instead of "using AI everywhere" (hype, overengineering, and high token costs), it combines **deterministic rules**, **ML intent classification**, a **controlled RAG-backed LLM**, and **human escalation** — backed by a **weighted decision matrix (4.55 / 5.00)** and live traceable KPIs.

> 📄 **Executive Report (5 pages, 1-page Executive Summary):** [`docs/EXECUTIVE_REPORT.pdf`](docs/EXECUTIVE_REPORT.pdf) · **Full Analysis & Weighted Matrix:** [`docs/CASE_ANALYSIS.md`](docs/CASE_ANALYSIS.md)

---

## 🎯 About the Project

A mid-sized fictional e-commerce company (**Loja Aurora**) handling ~25,000 support requests per month needs to reduce average response time (from 9 hours to instant) and operational costs without compromising service quality or adherence to internal policies.

### 🏗️ Hybrid Pipeline Architecture

```mermaid
flowchart TD
    A["Customer message"] --> G["Layer 0 · Guardrails"]
    G -->|prompt injection / abuse| X["Safe response + log"]
    G -->|frustrated / offensive| H["Human escalation (ticket)"]
    G --> R["Layer 1 · Deterministic rules"]
    R -->|match| RR["Official policy reply (zero cost)"]
    R -->|no match| C["Layer 2 · ML intent classifier"]
    C -->|high confidence, no nuance| CR["Canned reply / order lookup"]
    C -->|low confidence or complex case| L["Layer 3 · Controlled LLM + RAG"]
    L --> V["Validation: confidence + cited sources"]
    V -->|approved| LR["Grounded contextual reply with sources"]
    V -->|rejected / error| H
```

### 🌟 Key Features

1. **🛡️ Guardrails (Layer 0):** blocks prompt injection attempts and oversized inputs; routes offensive/frustrated messages directly to human support.
2. **⚡ Deterministic Rules Engine (Layer 1):** handles highly predictable queries (business hours, return policy, free shipping, payment methods) at zero token cost with `rule_id` auditability. Editable from the dashboard without redeployment.
3. **🎯 Intent Classifier (Layer 2 — scikit-learn):** `TF-IDF (word + char n-grams) + Logistic Regression` pipeline trained across 7 classes (`entrega`, `rastreio`, `troca`, `reembolso`, `pagamento`, `cancelamento`, `outro`). Extracts order numbers (e.g., `10231`–`10236`) for deterministic order tracking and flags semantic complexity signals (e.g., *"tracking says delivered but nothing arrived"*) for Layer 3.
4. **🧠 Controlled LLM with RAG (Layer 3):** triggered only when semantic interpretation is needed. Retrieves chunks strictly from authorized sources (`faq`, `policy`, `operational`) via **Supabase pgvector** (or local TF-IDF lexical fallback), calls **OpenAI `gpt-4o-mini`** with structured JSON Schema output, and validates both confidence and source citations before replying.
5. **🤝 Human Escalation & Agent Dashboard:** automatically opens tickets for low-confidence responses or explicit human requests. Authenticated agents (`bcrypt` + signed `HttpOnly` session cookies) reply directly inside the same conversation.
6. **📊 Business Metrics:** request distribution and average latency per layer, automation rate, escalation rate, LLM token usage, and estimated cost savings compared to an *"LLM everywhere"* baseline.

---

## 🚀 Tech Stack

- **Back-End:** Python 3.11+, Flask (Blueprints), Pydantic v2, bcrypt
- **Front-End:** Jinja2, Tailwind CSS (CDN), HTMX, Alpine.js
- **Machine Learning & AI:** scikit-learn (`TfidfVectorizer` + `LogisticRegression`), OpenAI (`gpt-4o-mini` + `text-embedding-3-small`)
- **Database:** Supabase (PostgreSQL + `pgvector`), with an automatic **In-Memory Store fallback** for local development and tests
- **Code Quality:** pytest and Ruff

---

## 📁 Repository Structure

```text
├── docs/
│   ├── ARCHITECTURE.md               # Stack and system architecture
│   ├── CASE_ANALYSIS.md              # M1D1 weighted decision matrix & KPI traceability
│   └── EXECUTIVE_REPORT.pdf          # 5-page executive report (1-page summary)
├── specs/                            # Functional specifications per module
│   ├── _template.md
│   ├── chat.md  ├── rules-layer.md  ├── classifier.md
│   ├── llm-rag.md  ├── escalation.md  └── dashboard.md
├── supabase/migrations/
│   ├── 001_create_accounts.sql
│   ├── 002_create_knowledge_base.sql # + pgvector and match_knowledge RPC
│   ├── 003_create_rules.sql
│   ├── 004_create_orders.sql
│   ├── 005_create_conversations_messages.sql
│   ├── 006_create_tickets.sql
│   └── 900_seed.sql
├── data/
│   ├── intents_dataset.csv           # Labeled dataset (175 samples, 7 classes)
│   └── knowledge/*.md                # Authorized knowledge base documents
├── scripts/
│   ├── generate_seed_sql.py          # Generates 900_seed.sql from app/seed.py
│   ├── bootstrap_supabase.py         # Seeds knowledge_base + embeddings + default agent
│   ├── evaluate_classifier.py        # 5-fold cross-validation report
│   └── build_executive_pdf.py        # Regenerates docs/EXECUTIVE_REPORT.pdf
├── app/
│   ├── __init__.py                   # create_app()
│   ├── config.py                     # Environment loading and fallback detection
│   ├── schemas.py                    # Pydantic v2 request schemas
│   ├── seed.py                       # Shared seed data
│   ├── api/v1.py                     # REST API endpoints (/api/v1/*)
│   ├── web.py                        # HTML + HTMX pages
│   ├── repositories/                 # Abstract Store, MemoryStore, SupabaseStore
│   ├── services/                     # pipeline, guardrails, rules, classifier, retriever, llm, escalation, metrics, auth, knowledge, tickets
│   └── templates/                    # Jinja2 templates (chat, login, tickets, metrics, knowledge)
├── tests/                            # pytest suite (24 tests)
├── pyproject.toml
└── run.py
```

---

## 🔌 REST API Endpoints (`/api/v1`)

| Method | Endpoint | Description | Auth |
| :--- | :--- | :--- | :--- |
| `GET` | `/health` | Application health and active mode (`in-memory` / `production`) | No |
| `POST` | `/api/v1/chat` | Processes a customer message through the hybrid pipeline | No |
| `GET` | `/api/v1/conversations/:id` | Returns full conversation history | No |
| `POST` | `/api/v1/sign-in` | Agent login (issues signed `HttpOnly` session cookie) | No |
| `POST` | `/api/v1/auth/sign-out` | Clears the active session | No |
| `GET` | `/api/v1/auth/me` | Returns the authenticated agent | Yes |
| `GET` | `/api/v1/tickets` | Lists escalated tickets (`?status=open\|in_progress\|resolved`) | Yes |
| `GET` | `/api/v1/tickets/:id` | Returns ticket details and conversation messages | Yes |
| `POST` | `/api/v1/tickets/:id/reply` | Sends a human agent reply to the conversation | Yes |
| `PATCH` | `/api/v1/tickets/:id` | Updates ticket status | Yes |
| `GET` | `/api/v1/metrics` | Per-layer distribution, latency, tokens, and cost savings | Yes |
| `GET` / `POST` | `/api/v1/knowledge` | Lists or creates authorized knowledge base documents | Yes |
| `PATCH` | `/api/v1/knowledge/:id` | Updates or toggles a knowledge document | Yes |
| `POST` | `/api/v1/knowledge/reindex` | Recomputes vector embeddings (`pgvector`) | Yes |
| `GET` / `POST` | `/api/v1/rules` | Lists or creates deterministic rules (Layer 1) | Yes |
| `PATCH` | `/api/v1/rules/:id` | Updates or toggles a rule | Yes |

---

## 🛠️ Running Locally

### 1. Install dependencies

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

### 2. Configure environment variables (Optional)

```bash
cp .env.example .env
```

> **Resilient Local Mode:** Without `SUPABASE_*` or `OPENAI_API_KEY`, the app runs out of the box using the in-memory store, TF-IDF lexical retrieval, and extractive RAG fallback — ideal for local development, demos, and automated testing.

### 3. Start the server

```bash
flask --app run run --debug
```

Open in your browser:
- **Customer Chat:** http://127.0.0.1:5000/
- **Agent Dashboard Login:** http://127.0.0.1:5000/painel/login
  - Default credentials in memory mode: `atendente@loja-aurora.com` / `aurora123`
- **Metrics Dashboard:** http://127.0.0.1:5000/painel/metricas
- **Knowledge Base & Rules:** http://127.0.0.1:5000/painel/conhecimento

### 4. (Optional) Connect to Supabase

1. Run `supabase/migrations/001_*.sql` through `006_*.sql` and `900_seed.sql` in your Supabase SQL Editor.
2. Fill in `SUPABASE_URL`, `SUPABASE_SERVICE_ROLE_KEY`, and `OPENAI_API_KEY` in `.env`.
3. Seed the knowledge base with embeddings and create the default agent:

```bash
python scripts/bootstrap_supabase.py
```

---

## 🧪 Tests, Classifier Evaluation & Lint

```bash
# Automated test suite (24 tests)
pytest

# 5-fold cross-validation of the intent classifier
python scripts/evaluate_classifier.py

# Lint and formatting check with Ruff
ruff check .
ruff format --check .
```
