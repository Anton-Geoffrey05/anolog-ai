# Anolog AI – OpsSage AI

**Intelligent IT Incident Detection, Investigation and Resolution Platform**

## Overview

OpsSage AI is an AI-powered IT incident intelligence platform designed to automate application log analysis, detect anomalous system behaviour, identify recurring error patterns and assist developers in investigating potential root causes.

The platform combines machine learning, semantic search and retrieval-augmented generation to provide evidence-based incident investigation and resolution recommendations.

## Problem Statement

Modern applications generate large volumes of logs. Manually investigating these logs to identify abnormal behaviour and determine root causes is time-consuming and inefficient.

OpsSage AI aims to streamline this process through automated log analysis and intelligent incident investigation.

## Key Features

- Application log ingestion and preprocessing
- Machine learning-based anomaly detection
- Error pattern clustering
- Incident correlation
- Root-cause investigation assistance
- Knowledge-base retrieval
- AI-generated resolution recommendations
- Interactive incident monitoring dashboard

## Technology Stack

| Component | Technology |
|---|---|
| Programming | Python |
| Data Processing | Pandas, NumPy |
| Anomaly Detection | Scikit-learn, Isolation Forest |
| Error Clustering | DBSCAN, TF-IDF |
| Embeddings | Sentence Transformers |
| Vector Search | FAISS |
| LLM Inference | Groq API, Ollama |
| RAG | Custom Python pipeline |
| Backend | FastAPI |
| Frontend | React, Vite, Tailwind CSS |
| Database | SQLite, SQLAlchemy |
| Testing | Pytest |
| Version Control | Git, GitHub |

## System Architecture

Application Logs → Log Ingestion → Preprocessing → Feature Extraction → Anomaly Detection → Error Clustering → Incident Correlation → Root-Cause Investigation → Knowledge Retrieval → AI Resolution Recommendations → Human Verification.

## Project Structure

```text
anolog-ai/
├── backend/
├── frontend/
├── data/
├── models/
├── notebooks/
├── docs/
├── scripts/
├── tests/
├── requirements.txt
├── .env.example
└── README.md
```

## Installation

1. Clone the repository:

```bash
git clone https://github.com/Anton-Geoffrey05/anolog-ai.git
cd anolog-ai
```

2. Create a Python virtual environment:

```bash
python -m venv venv
```

3. Activate it on Windows:

```powershell
venv\Scripts\activate
```

4. Install dependencies:

```bash
pip install -r requirements.txt
```

5. Run the backend:

```bash
python -m uvicorn backend.app.main:app --reload
```

6. Open API documentation:

```text
http://127.0.0.1:8000/docs
```

## Development Status

The project is under active development.

- [x] Initial project architecture
- [x] FastAPI backend foundation
- [x] API health checks
- [x] Centralized configuration and logging
- [x] API versioning and exception handling
- [ ] Dataset collection and exploration
- [ ] Machine learning pipeline
- [ ] Incident intelligence engine
- [ ] RAG integration
- [ ] Frontend dashboard
- [ ] Deployment

## Project Objective

Build a maintainable and extensible IT incident intelligence platform that helps software engineers detect, investigate and resolve application issues more efficiently.

## License

To be decided.