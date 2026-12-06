# Anolog AI – OpsSage AI

**Intelligent IT Incident Detection, Investigation and Root-Cause Analysis Platform**

OpsSage AI is an AI-powered IT incident intelligence platform designed to help software engineers investigate application logs, identify anomalous system behaviour, correlate related events and generate explainable incident investigation reports.

The platform combines machine learning, log clustering, rule-based root-cause analysis and Retrieval-Augmented Generation (RAG) to assist technical teams in understanding potential infrastructure incidents.

---

## 1. Problem Statement

Modern cloud applications generate large volumes of application and infrastructure logs. Manually analysing these logs to identify abnormal behaviour, correlate related events and investigate possible root causes can be time-consuming.

OpsSage AI addresses this challenge by combining automated anomaly detection, log pattern analysis, incident correlation and knowledge-based investigation assistance in a unified platform.

## 2. Key Features

- **Log Analysis:** Preprocessing and normalization of OpenStack application logs.
- **Anomaly Detection:** Isolation Forest-based detection of unusual system and VM-level behaviour.
- **Log Clustering:** TF-IDF feature extraction and DBSCAN clustering to identify recurring log patterns.
- **Incident Correlation:** Groups related log events into investigation candidates.
- **Root-Cause Analysis:** Rule-based identification of potential infrastructure failure patterns.
- **Knowledge-Base Retrieval:** Retrieves relevant technical information from Markdown runbooks.
- **RAG Investigation Reports:** Combines incident evidence and retrieved knowledge to generate structured investigation reports.
- **LLM Provider Integration:** Provider-independent integration design supporting Groq and Ollama.
- **Interactive Dashboard:** Displays incident statistics, priorities, anomaly information and investigation records.
- **Incident Management:** Search, filter, paginate and inspect investigation candidates.
- **Human Review:** Presents probable causes as investigation hypotheses rather than confirmed diagnoses.

## 3. Technology Stack

| Component | Technologies |
|---|---|
| Programming Language | Python |
| Data Processing | Pandas, NumPy |
| Machine Learning | Scikit-learn |
| Anomaly Detection | Isolation Forest |
| Feature Extraction | TF-IDF |
| Log Clustering | DBSCAN |
| Backend | FastAPI, Uvicorn |
| Database | SQLite, SQLAlchemy |
| RAG | Custom Python pipeline |
| Retrieval | TF-IDF, scikit-learn |
| LLM Integration | Groq API, Ollama |
| Frontend | React, Vite |
| Styling | Tailwind CSS |
| Charts | Recharts |
| API Communication | Axios |
| Reverse Proxy | Nginx |
| Containerization | Docker, Docker Compose |
| Version Control | Git, GitHub |

## 4. System Architecture

```text
OpenStack Application Logs
          |
          v
Log Preprocessing and Normalization
          |
          v
Feature Engineering
          |
          v
Isolation Forest Anomaly Detection
          |
          v
TF-IDF Log Representation
          |
          v
DBSCAN Log Clustering
          |
          v
Incident Correlation
          |
          v
Rule-Based Root-Cause Analysis
          |
          v
Knowledge-Base Retrieval
          |
          v
RAG Investigation Report
          |
          v
FastAPI Backend and SQLite
          |
          v
React Dashboard
          |
          v
Human Investigation and Review
```

The dataset analysis and machine-learning pipeline produce processed investigation candidates. The FastAPI application exposes these results through REST APIs, while the React frontend provides the investigation interface.

## 5. Machine Learning and Incident Intelligence

### 5.1 Anomaly Detection

Isolation Forest is used to identify unusual behaviour in system-level and VM-level operational features.

The model identifies observations that differ from normal patterns and assigns anomaly-related outputs used by the incident correlation process.

### 5.2 Log Clustering

TF-IDF converts normalized log templates into numerical feature representations.

DBSCAN groups similar log templates and identifies noise points that do not belong to established clusters.

### 5.3 Incident Correlation

The incident correlation engine combines information such as:

- Time windows
- Application components
- Log clusters
- Warning and error counts
- Anomaly detection outputs

The resulting records are investigation candidates, not independently confirmed production incidents.

### 5.4 Root-Cause Analysis

A rule-based analysis engine examines known error patterns and associated evidence to identify probable failure explanations.

The results include evidence, alternative explanations, recommended investigation actions and assessment classifications.

Root-cause findings are hypotheses requiring human verification.

## 6. Retrieval-Augmented Generation (RAG)

The RAG pipeline combines incident evidence with technical knowledge-base documents.

Its workflow consists of:

1. Processing Markdown runbooks.
2. Splitting documents into overlapping text chunks.
3. Representing text using TF-IDF features.
4. Retrieving relevant knowledge chunks.
5. Combining retrieved knowledge with incident evidence.
6. Generating a structured investigation report.

The current retrieval implementation uses TF-IDF rather than dense vector embeddings or FAISS.

### LLM Provider Support

The LLM integration is designed to support:

- Groq API
- Ollama local inference

If an LLM provider is unavailable or not configured, the application can generate a deterministic fallback report using the available evidence and retrieved knowledge.

LLM provider connectivity and generated output should be independently tested before relying on them.

## 7. Project Structure

```text
anolog-ai/
|
|-- backend/
|   |-- app/
|       |-- api/
|       |-- core/
|       |-- ml/
|       |-- models/
|       |-- services/
|
|-- frontend/
|   |-- public/
|   |-- src/
|       |-- pages/
|       |-- services/
|
|-- data/
|   |-- knowledge_base/
|   |   |-- processed/
|   |   |-- runbooks/
|   |
|   |-- processed/
|       |-- openstack/
|
|-- scripts/
|
|-- Dockerfile
|-- docker-compose.yml
|-- requirements.txt
|-- .dockerignore
|-- .gitignore
|-- .gitattributes
|-- README.md
```

## 8. Installation and Local Development

### Prerequisites

- Python 3.12
- Node.js and npm
- Git

### Backend Setup

Clone the repository:

```bash
git clone https://github.com/Anton-Geoffrey05/anolog-ai.git
cd anolog-ai
```

Create and activate the Python virtual environment:

```powershell
py -3.12 -m venv venv
.\venv\Scripts\Activate.ps1
```

Install Python dependencies:

```powershell
pip install -r requirements.txt
```

Initialize and seed the SQLite database:

```powershell
python scripts/seed_database.py
```

Start the FastAPI server:

```powershell
uvicorn backend.app.main:app --reload
```

Backend API:

```text
http://127.0.0.1:8000
```

Interactive API documentation:

```text
http://127.0.0.1:8000/docs
```

### Frontend Setup

Open another terminal:

```powershell
cd frontend
npm install
npm run dev
```

Frontend development URL:

```text
http://localhost:5173
```

The frontend development environment uses the API base URL configured in `frontend/.env`.

## 9. Docker Deployment

Docker Compose runs the backend, frontend and persistent SQLite storage.

Build and start the containers:

```powershell
docker compose up --build -d
```

Check container status:

```powershell
docker compose ps
```

View backend logs:

```powershell
docker compose logs -f backend
```

View frontend logs:

```powershell
docker compose logs -f frontend
```

Application URLs:

| Service | URL |
|---|---|
| React Dashboard | http://localhost:5173 |
| FastAPI Backend | http://localhost:8000 |
| API Documentation | http://localhost:8000/docs |

The frontend is served through Nginx, which forwards API requests to the FastAPI backend.

SQLite data is persisted using a Docker named volume.

To stop the containers:

```powershell
docker compose down
```

To stop containers and remove the named database volume:

```powershell
docker compose down -v
```

**Warning:** The second command deletes the persisted Docker database volume.

## 10. API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/v1/incidents/` | Retrieve investigation candidates |
| GET | `/api/v1/incidents/{candidate_id}` | Retrieve an individual candidate |
| GET | `/api/v1/incidents/findings/{finding_id}/report` | Generate an RCA investigation report |

The incident listing endpoint supports priority filtering, pagination and result limits.

Example:

```text
GET /api/v1/incidents/?priority=HIGH&limit=5
```

## 11. Dataset Information

The project uses the OpenStack LogHub dataset for log analysis and anomaly investigation.

Processed project artifacts include:

- Normalized OpenStack log records.
- System-level and VM-level feature datasets.
- Log clustering outputs.
- Incident correlation candidates.
- Rule-based root-cause findings.
- Knowledge-base documents and processed retrieval chunks.

The processed incident dataset currently contains 2,428 investigation candidates.

The model's anomaly flags and priority classifications are intended to support investigation. They should not be interpreted as validated production incident predictions.

## 12. Important Limitations

- Anomaly detection has not been independently validated against a complete ground-truth incident dataset.
- Isolation Forest flags indicate unusual observations, not necessarily confirmed failures.
- Incident priorities are based on heuristic correlation logic.
- Rule-based root-cause findings are hypotheses requiring operator verification.
- TF-IDF retrieval is lightweight keyword-oriented retrieval, not dense semantic vector search.
- Deterministic fallback reports are available when LLM generation is unavailable.
- Live Groq and Ollama integration requires separate connectivity and response testing.
- The current application focuses on processed OpenStack investigation data rather than a fully deployed live log-ingestion pipeline.

## 13. Development Status

- [x] FastAPI backend foundation
- [x] Centralized configuration and logging
- [x] API versioning and exception handling
- [x] Log preprocessing and feature engineering
- [x] Isolation Forest anomaly detection
- [x] TF-IDF log clustering
- [x] Incident correlation
- [x] Rule-based root-cause analysis
- [x] Knowledge-base processing
- [x] TF-IDF-based knowledge retrieval
- [x] RAG investigation report generation with fallback
- [x] SQLite database integration
- [x] Incident REST APIs
- [x] React dashboard
- [x] Incident investigation interface
- [x] RCA reports interface
- [x] Docker and Docker Compose integration
- [x] Nginx reverse proxy configuration

## 14. Project Objective

The objective of OpsSage AI is to provide an explainable and extensible IT incident investigation assistant that helps engineers analyse system behaviour, identify unusual log patterns and investigate potential infrastructure failures more efficiently.

The platform is designed to support human decision-making rather than replace technical investigation and operational verification.

## License

To be decided.
