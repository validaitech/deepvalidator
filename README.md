# DeepValidator 🚀

**AI Testing & Monitoring Platform for Trustworthy Models**

DeepValidator is a comprehensive platform for testing and monitoring AI applications including:
- Multi-tool calling agents
- RAG (Retrieval-Augmented Generation) applications  
- Text generation models
- Summarization agents
- Model and data validation
- Real-time monitoring and alerting

## Architecture

```
DeepValidator/
├── backend/     # FastAPI backend with validation engine
├── frontend/    # Next.js frontend with modern UI
└── monitoring/  # Prometheus, Grafana stack
```

## Quick Start

1. **Clone and setup**:
```bash
git clone <repo>
cd DeepValidator
```

2. **Start all services**:
```bash
docker-compose up -d
```

3. **Access the application**:
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- Grafana: http://localhost:3001

## Features

### 🤖 Multi-Agent Testing
- Tool-calling agent validation
- Workflow reliability testing
- Error propagation analysis

### 📚 RAG Validation
- Retrieval precision metrics
- Context relevance scoring
- Hallucination detection

### 📊 Real-time Monitoring
- Prometheus metrics collection
- Grafana dashboards
- OpenTelemetry tracing

### 🧪 Custom Testing Engine
- YAML/JSON test configurations
- Multiple evaluation metrics
- Automated report generation

## Development

See individual README files in `backend/` and `frontend/` directories for detailed setup instructions.
