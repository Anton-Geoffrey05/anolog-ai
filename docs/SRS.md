# Software Requirements Specification (SRS)

## Project: Anolog AI – OpsSage AI

**Version:** 1.0  
**Status:** Initial Development Specification  
**Category:** Artificial Intelligence and IT Operations

## 1. Introduction

### 1.1 Purpose

This document defines the software requirements, system capabilities, architecture and operational expectations of OpsSage AI.

The purpose of the platform is to automate application log analysis, detect abnormal system behaviour and assist software engineers in investigating IT incidents.

### 1.2 Scope

OpsSage AI is an AI-powered IT incident intelligence platform.

It will provide:

- Application log ingestion.
- Log preprocessing and normalization.
- Machine learning-based anomaly detection.
- Error pattern clustering.
- Incident correlation.
- Root-cause investigation assistance.
- Knowledge retrieval.
- AI-powered resolution recommendations.
- Interactive monitoring dashboard.

### 1.3 Intended Users

1. Software Developers
2. Backend Engineers
3. DevOps Engineers
4. System Administrators
5. IT Operations Teams

## 2. Overall Description

### 2.1 Product Perspective

OpsSage AI will operate as a web-based application consisting of a React frontend, FastAPI backend, machine learning processing modules and a database.

### 2.2 Product Functions

The system will:

1. Accept application log files.
2. Parse and normalize log records.
3. Extract relevant features.
4. Identify anomalies using machine learning.
5. Cluster related error messages.
6. Correlate related events into incidents.
7. Retrieve relevant troubleshooting knowledge.
8. Generate resolution recommendations.
9. Present findings through a dashboard.
10. Maintain investigation history.

### 2.3 User Characteristics

Users should have basic knowledge of software applications and IT operations. Advanced machine learning knowledge will not be required to use the dashboard.

## 3. Functional Requirements

### FR-01: Log Ingestion

The system shall accept supported application log files for analysis.

### FR-02: Log Preprocessing

The system shall extract timestamps, severity levels, service names and log messages where available.

### FR-03: Feature Engineering

The system shall convert relevant log information into numerical or textual features suitable for machine learning.

### FR-04: Anomaly Detection

The system shall use Isolation Forest to identify potentially abnormal log patterns.

### FR-05: Error Clustering

The system shall group similar error messages using text representation and clustering techniques such as TF-IDF and DBSCAN.

### FR-06: Incident Correlation

The system shall correlate related abnormal events using available timestamps, services and error patterns.

### FR-07: Root-Cause Analysis

The system shall rank potential root causes based on available incident evidence and relationships between events.

### FR-08: Knowledge Retrieval

The system shall retrieve relevant troubleshooting information using semantic search and FAISS.

### FR-09: AI Assistance

The system shall generate investigation explanations and possible resolution recommendations using a configurable LLM provider.

### FR-10: Human Verification

The system shall allow engineers to review investigation results and recommended resolutions.

### FR-11: Incident History

The system shall maintain incident information and investigation records.

### FR-12: Dashboard

The system shall display incident statistics, anomaly information, severity distribution and investigation results.

## 4. Non-Functional Requirements

### 4.1 Performance

The system should process supported log datasets efficiently and provide measurable processing-time information.

### 4.2 Reliability

The system should handle malformed input files and unexpected processing errors without crashing the entire application.

### 4.3 Security

- API credentials shall be stored in environment variables.
- Sensitive configuration files shall not be committed.
- API inputs shall be validated.
- Uploaded files shall be checked before processing.

### 4.4 Maintainability

The application shall use modular architecture and separate API, business logic, database and ML components.

### 4.5 Scalability

The architecture should support future integration of larger datasets and additional machine learning models.

### 4.6 Usability

The frontend shall provide clear incident information and understandable investigation results.

## 5. System Architecture

The proposed processing workflow is:

Application Logs  
↓  
Log Ingestion  
↓  
Log Preprocessing  
↓  
Feature Extraction  
↓  
Isolation Forest Anomaly Detection  
↓  
DBSCAN Error Clustering  
↓  
Incident Correlation  
↓  
Root-Cause Analysis  
↓  
FAISS Knowledge Retrieval  
↓  
RAG-Based AI Investigation  
↓  
Resolution Recommendation  
↓  
Human Verification

## 6. Technology Requirements

| Layer | Technology |
|---|---|
| Programming Language | Python 3.12 |
| Data Processing | Pandas, NumPy |
| Machine Learning | Scikit-learn |
| Text Processing | TF-IDF |
| Clustering | DBSCAN |
| Embeddings | Sentence Transformers |
| Vector Search | FAISS |
| LLM Inference | Groq API, Ollama |
| Backend | FastAPI |
| Database | SQLite, SQLAlchemy |
| Frontend | React, Vite, Tailwind CSS |
| Testing | Pytest |
| Deployment | Docker |

## 7. Hardware and Software Requirements

### Hardware

- Computer with Windows 11 or a supported operating system.
- Minimum 8 GB RAM recommended for basic development.
- Additional RAM and GPU resources may be required for larger local language models.

### Software

- Python 3.12
- Visual Studio Code
- Git
- Modern web browser
- Node.js for frontend development
- Ollama if local LLM inference is selected.

## 8. Expected Outcomes

The completed platform is expected to:

1. Reduce manual application log investigation effort.
2. Identify potentially abnormal log events.
3. Group related error patterns.
4. Assist engineers in identifying probable root causes.
5. Retrieve relevant troubleshooting knowledge.
6. Generate explainable resolution recommendations.
7. Provide a centralized incident monitoring interface.

## 9. Project Limitations

- Anomaly detection results depend on input data quality and feature engineering.
- Root-cause suggestions are probabilistic and require engineering verification.
- LLM recommendations may contain inaccuracies.
- Free hosted inference APIs may impose usage limits.
- Local LLM performance depends on available hardware.

## 10. Future Enhancements

- Real-time log streaming.
- Integration with monitoring platforms.
- Multi-service incident correlation.
- Advanced anomaly detection models.
- Role-based access control.
- Notification and incident alerting.
- Cloud deployment and distributed processing.

## 11. Conclusion

OpsSage AI aims to provide an intelligent and modular solution for IT incident investigation by combining machine learning, semantic retrieval and generative AI. The platform is designed to support engineers through automated analysis while keeping final investigation and resolution decisions under human control.