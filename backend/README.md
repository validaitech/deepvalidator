# Backend for DeepValidator

## Run locally (without Docker)

1. Create and activate venv

```bash
python -m venv .venv
. .venv/bin/activate  # Windows: .venv\Scripts\activate
```

2. Install dependencies

```bash
pip install -r requirements.txt
```

3. Set env vars (create .env if needed)

```bash
cp .env.example .env  # or copy manually
```

4. Start API

```bash
z
```

Open http://localhost:8000/docs

## Environment (.env)

```
ENVIRONMENT=development
DATABASE_URL=postgresql+asyncpg://deepvalidator:deepvalidator_pass@localhost:5432/deepvalidator
REDIS_URL=redis://localhost:6379/0
OPENAI_API_KEY=
ANTHROPIC_API_KEY=
PINECONE_API_KEY=
PINECONE_ENVIRONMENT=
```

## Directory Layout

- app/api/v1: API endpoints
- app/core: config, db, logging
- app/data: data validator
- app/model: model validator
- app/orchestrator: test runner, agent manager
- app/monitor: metrics collector, middleware
- app/reports: report generator
- app/models: SQLAlchemy models
- app/schemas: Pydantic schemas

