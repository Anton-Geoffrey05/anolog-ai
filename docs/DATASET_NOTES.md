# Dataset Documentation – Anolog AI

## Primary Dataset: OpenStack

**Dataset Collection:** LogHub

**Source:** https://github.com/logpai/loghub

**Download:** https://zenodo.org/records/8196385/files/OpenStack.tar.gz?download=1

### Dataset Description

The OpenStack dataset contains cloud infrastructure logs generated using CloudLab infrastructure.

It includes normal log records and abnormal cases produced through failure injection.

### Reported Dataset Statistics

- Number of log lines: 207,820
- Reported raw size: 58.61 MiB
- Dataset category: Distributed systems
- Research application: Log anomaly detection

### Local Storage

```text
data/raw/loghub/openstack/
├── archive/
└── extracted/
```

### Intended Usage

The dataset will be used for:

1. Exploratory Data Analysis.
2. Log format analysis.
3. Data quality assessment.
4. Log preprocessing.
5. Feature engineering.
6. Anomaly detection experiments.

### Data Integrity

Original downloaded files will remain unchanged. All preprocessing operations will generate separate processed datasets.

### Attribution and Usage Conditions

The LogHub datasets are provided for research or academic work. Refer to the official LogHub repository and include the relevant research citations when using or distributing the data.

### References

- LogHub repository: https://github.com/logpai/loghub
- DeepLog: Anomaly Detection and Diagnosis from System Logs through Deep Learning (2017).
- LogHub: A Large Collection of System Logs for AI-driven Log Analytics (2023).

## Exploratory Data Analysis Results

### Dataset Statistics

- Dataset: OpenStack (LogHub)
- Total log records: 207,820
- Normal scenario records: 189,386
- Abnormal scenario records: 18,434
- Known anomaly VM identifiers: 4
- Records associated with known anomaly VMs: 100
- Unique VM identifiers identified: 2,069

### Log Level Distribution

| Log Level | Count |
|---|---:|
| INFO | 204,506 |
| WARNING | 3,118 |
| ERROR | 194 |
| CRITICAL | 2 |

### Data Quality Results

- Parsing failures: 0
- Missing timestamps: 0
- Missing process IDs: 0
- Missing log levels: 0
- Missing components: 0
- Exact duplicate raw log records: 0
- Missing VM identifiers: 156,267 (expected for records without VM context)

### Timestamp Range

- Start: 2017-05-14 19:39:01.445
- End: 2017-05-17 12:02:35.320

### Output

EDA results are stored in:

`data/processed/openstack/openstack_eda_records.csv`

The original dataset remains unchanged.

## Log Pattern Analysis

### HTTP Request Distribution

| Method | Count |
|---|---:|
| GET | 90,475 |
| POST | 6,194 |
| DELETE | 2,064 |

### HTTP Response Status Distribution

| Status Code | Count |
|---|---:|
| 200 | 90,633 |
| 202 | 2,065 |
| 204 | 2,064 |
| 404 | 3,969 |
| 503 | 2 |

### Request Correlation

- Records containing request IDs: 192,174

### VM Lifecycle Events

| Event | Count |
|---|---:|
| VM Resumed | 4,132 |
| VM Stopped | 2,067 |
| VM Started | 2,066 |
| VM Paused | 2,066 |

### Response Time Statistics

- Records with response times: 98,733
- Mean: 0.234051 seconds
- Median: 0.259578 seconds
- Standard deviation: 0.104998 seconds
- Maximum: 4.164472 seconds

### Key Observations

1. GET requests dominate API activity.
2. Request identifiers enable cross-component log correlation.
3. VM lifecycle events provide useful operational context.
4. Response-time variations can support latency anomaly detection.
5. Log severity alone is insufficient for identifying anomalies.

## Initial Data Preprocessing

### Preprocessing Script

`scripts/preprocess_logs.py`

### Input Dataset

`data/processed/openstack/openstack_eda_records.csv`

### Output Dataset

`data/processed/openstack/openstack_preprocessed.csv`

### Dataset Dimensions

- Total records: 207,820
- Total columns: 21
- Empty messages preserved: 8
- Missing timestamps: 0

### Extracted Features

1. Timestamp and date features
2. Process ID
3. Log severity
4. OpenStack component
5. Normalized log message
6. VM instance identifier
7. Dataset scenario classification
8. Known anomaly VM association
9. HTTP method
10. HTTP status code
11. Response time
12. Request ID
13. VM lifecycle event
14. Event hour
15. Day of week
16. Message character length
17. Message word count

### Preprocessing Validation

- Original records preserved.
- No timestamp conversion failures.
- Empty log messages retained.
- Missing VM identifiers preserved.
- Original raw log records retained.
- Processed dataset generated successfully.

### Output Format

CSV

### Output File

`openstack_preprocessed.csv`