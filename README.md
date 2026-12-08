# Oracle Release Notes Agent

Turns Oracle Fusion Cloud **What's New** release notes into short, structured **enablement briefs**: ordered setup steps, a deduplicated security matrix, and unsupported-feature flags. Consultants stop reading full release notes, double-checking access, and going back and forth on cross-module dependencies.

> **Status:** In development. Scope for the MVP is Oracle Procurement, releases 25A to 26D.

---

## The problem

Each quarterly Oracle update ships dozens of features per module. For every feature, a consultant has to work out:

- **What to switch on, and in what order:** profile options, opt-ins (sometimes in *other* offerings), index and search setup
- **What security to add:** new privileges and duty roles, existing ones that are now required, and some that aren't in any predefined role
- **Who else is involved:** a Procurement feature can depend on Product Hub (`EGP_`) or Supplier Model (`POZ_`) setup
- **What it can't do yet:** "Features not supported" lists that change from update to update

Doing this by hand across 3 to 5 features (or a whole release) is slow, and privileges get missed or double counted.

## What it produces

**1. Enablement brief** for 1 to 5 selected features:

| # | Step | Where | Owner |
|---|---|---|---|
| 1 | Opt in to *Search Items Using the New User Interface* | Offerings > Product Management | PIM |
| 2 | Configure item index and view; build index at startup | Configure Index / Configure View | PIM |
| 3 | Set up item class data security *(only if Product Hub is licensed)* | Item class setup | PIM / Security |
| 4 | Set `ORA_PO_PURCHASE_ORDERS_REDWOOD_ENABLED` = Y | Manage Administrator Profile Values | Procurement |
| 5 | Add the privileges below to a configured job role | Security Console | Security |

| Code | Type | Status | Needed by |
|---|---|---|---|
| `PO_MANAGE_PO_WITH_REDWOOD_PRIV` | Privilege | New | Redwood: Create and Edit POs |
| `ORA_PO_LOV_DEFAULTING_REST_DUTY` | Duty role | New | Redwood: Create and Edit POs |
| `EGP_VIEW_PRODUCT_MGT_SEARCH_PRIV` | Privilege | Existing (Product Hub) | Redwood: Create and Edit POs |
| ... | | | |

Plus watch-outs (cross-module dependencies, privileges not in seeded roles) and the "not supported" list.

*Example from Procurement 25A, "Redwood: Create and Edit Purchase Orders".*

**2. Release overview:** one row per feature in a module's release, showing opt-in type, new security count, cross-module flag and limitation count. Filterable.

**3. Excel export** of the security matrix, ready for role design workbooks.

---

## Architecture

**Core principle:** use the LLM at the edges (reading notes, understanding questions) and plain code in the middle (counting, deduping, ordering). That's where the accuracy comes from.

### Ingestion (offline, once per release)

```mermaid
flowchart LR
    A[Fetch<br/>What's New HTML + hash] --> B[Parse<br/>split by feature and heading]
    B --> C[Extract<br/>regex + LLM to schema]
    C -->|validator fails| D[Review queue]
    C -->|passes| E[(Load<br/>Postgres + pgvector)]
    D --> E
    style C fill:#1240e0,color:#fff
```

- **Fetch:** downloads release notes and stores them with a content hash, so post-publish edits by Oracle are detected.
- **Parse:** BeautifulSoup splits on feature titles and the standard sections (*Steps to Enable*, *Tips and Considerations*, *Key Resources*, *Access Requirements*).
- **Extract:** regex pulls every `_PRIV`, `_DUTY` and `ORA_` profile code; the LLM fills a Pydantic schema (steps, owners, conditions, dependencies, limitations).
- **Validate:** every regex-found code must appear in the LLM output. Failures go to a human review queue.

### Query (online, per question)

```mermaid
flowchart LR
    Q([Consultant question]) --> R[Router<br/>scope + intent]
    R --> S[Resolve<br/>name to feature IDs]
    S --> A[Aggregate<br/>SQL, dedupe, order]
    A --> O[Render<br/>brief, overview, Excel]
    R -.->|free-form question| G[RAG Q&A<br/>with citations]
    G -.-> O
    style R fill:#1240e0,color:#fff
    style G fill:#1240e0,color:#fff
```

The router is an LLM with four fixed tools (`resolve_features`, `get_brief`, `get_release_overview`, `search_notes`). It's predictable, cheap and easy to debug. Blue boxes use an LLM; everything else is deterministic.

### Data model

```mermaid
erDiagram
    FEATURES ||--o{ SETUP_STEPS : has
    FEATURES ||--o{ FEATURE_SECURITY : requires
    SECURITY_ITEMS ||--o{ FEATURE_SECURITY : used_by
    FEATURES ||--o{ LIMITATIONS : has
    FEATURES ||--o{ DEPENDENCIES : depends_on
    FEATURES {
        uuid id PK
        text module
        text release
        text title
        text opt_in_type
        text raw_text
        vector embedding
        text content_hash
    }
    SETUP_STEPS {
        uuid feature_id FK
        int step_order
        text action
        text location
        text owner_area
        text condition
    }
    SECURITY_ITEMS {
        text code PK
        text name
        text type
        text module_prefix
    }
    FEATURE_SECURITY {
        uuid feature_id FK
        text code FK
        bool is_new
        bool is_optional
        bool not_in_seeded_role
    }
    LIMITATIONS {
        uuid feature_id FK
        text capability
    }
    DEPENDENCIES {
        uuid feature_id FK
        text depends_on_type
        text reference
    }
```

---

## Tech stack

| Layer | Tool |
|---|---|
| Parsing | Python, BeautifulSoup |
| Extraction | LLM structured outputs + Pydantic |
| Storage | Supabase (Postgres + pgvector) |
| API | FastAPI |
| UI | Streamlit |
| Output | Jinja2 markdown templates, openpyxl |
| Testing | pytest |

## Repository structure

```
oracle-release-notes-agent/
├── ingest/          # fetch.py, parse.py
├── extract/         # regex.py, schema.py, llm.py, validate.py
├── db/              # migrations/, load.py, embed.py
├── core/            # aggregate.py, order.py, resolve.py
├── render/          # templates/brief.md.j2, excel.py
├── app/             # api.py, router.py, streamlit_app.py
├── eval/            # gold/, run_eval.py
├── tests/
├── data/raw/        # downloaded release notes (gitignored)
├── .env.example
└── requirements.txt
```

## Getting started

```bash
git clone https://github.com/PranavsProjects/oracle-release-notes-agent.git
cd oracle-release-notes-agent
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # add your keys
```

`.env` needs:

```
DATABASE_URL=postgresql://...      # Supabase connection string
SUPABASE_URL=...
SUPABASE_KEY=...
LLM_API_KEY=...
LLM_MODEL=...
EMBEDDING_MODEL=...
```

### Usage (planned)

```bash
# Ingest a module's release notes
python -m ingest.fetch --module procurement --release 25A
python -m ingest.run   --module procurement --release 25A

# Review features that failed validation
python -m extract.review

# Run the API and UI
uvicorn app.api:app --reload
streamlit run app/streamlit_app.py

# Run the evaluation
python -m eval.run_eval
```

---

## Evaluation

A hand-labeled gold set (target: 50 Procurement features across 25A to 26D) measures:

| Metric | Target |
|---|---|
| Privilege / duty role recall | 100% (regex-validated) |
| Profile option recall | 100% |
| Setup step accuracy | ≥ 90% |
| Owner area accuracy | ≥ 90% |

*Results will be published here once the gold set is complete.*

## Roadmap

- [ ] **M1: First brief** (Jan 6): parser, extraction + validation, database, brief renderer, Excel export
- [ ] **M2: Usable MVP** (Jan 22): release overview, Streamlit UI, feature resolver, router, eval report, deployment
- [ ] **M3:** free-form Q&A with citations, release-to-release diffing, Product Management module
- [ ] **Later:** client-aware mode (compare against a client's role export and requirements)

## Notes

- Built entirely on **publicly available** Oracle documentation. Not affiliated with or endorsed by Oracle.
- Generated briefs are a starting point; always verify against the source release notes before configuring a client environment.
- No client data is stored or processed.
