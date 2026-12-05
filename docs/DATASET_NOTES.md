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


## Feature Engineering

### Feature Engineering Script
`scripts/engineer_features.py`

### Input Dataset
`data/processed/openstack/openstack_preprocessed.csv`

### Output Dataset
`data/processed/openstack/openstack_minute_features.csv`

### Aggregation Strategy
- Aggregation interval: 1 minute
- Aggregation level: System-wide
- Only active time windows are retained.
- Events from API, Compute and Scheduler logs are combined.
- Empty time windows are excluded to avoid artificial zero-activity records.

### Dataset Dimensions
- Original log records: 207,820
- Aggregated feature records: 1,772
- Total columns: 24
- Numerical model features: 21
- Normal windows: 1,634
- Abnormal-scenario windows: 138
- Mixed-label windows: 0

### Engineered Feature Groups

1. Activity features
   - Total log count

2. Severity features
   - INFO count
   - WARNING count
   - ERROR count
   - CRITICAL count

3. HTTP features
   - HTTP request count
   - HTTP 4xx count
   - HTTP 5xx count

4. Response-time features
   - Response-time observation count
   - Mean response time
   - Maximum response time
   - Response-time standard deviation

5. VM lifecycle features
   - VM started count
   - VM stopped count
   - VM paused count
   - VM resumed count

6. Diversity features
   - Unique components
   - Unique VM identifiers
   - Unique request identifiers

7. Message features
   - Average content length
   - Average word count

### Evaluation Metadata
- Dataset scenario classification is retained separately.
- Known anomaly VM associations are retained separately.
- Neither field is used as a model input feature.
- Scenario labels represent dataset-level classifications and are not independently verified labels for every log event.

### Feature Validation
Validation script: `scripts/validate_features.py`

Validation results:
- Duplicate time windows: 0
- Missing values: 0
- Infinite values: 0
- Severity count mismatches: 0
- Empty windows: 0
- Negative response times: 0
- Invalid HTTP error counts: 0
- Chronological ordering: PASS

Overall validation result: PASS


## Day 4 – Anomaly Detection and Per-VM Operational Analysis

### 1. System-Wide Isolation Forest

- Observations: 1,772
- Model: Isolation Forest
- Estimators: 200
- Contamination: 0.05
- Random state: 42
- Predicted anomalies: 89 (5.02%)

The system-wide model identified unusual system activity, but all seven windows containing the 100 known anomaly-associated VM records were classified as normal.

The model primarily identified low-volume activity and differences in source coverage.

### 2. VM-Minute Isolation Forest

- Observations: 3,570
- Features: 21
- Predicted anomalies: 144 (4.03%)
- Known anomaly-associated VM observations: 8

All eight observations containing known anomaly-associated VM records were classified as normal.

Investigation showed that VM-associated records were exclusively INFO-level and did not contain HTTP response or response-time measurements. This limited the usefulness of several operational features.

### 3. Per-VM Operational Feature Engineering

Generated datasets:

- `openstack_vm_operation_features.csv`
- `openstack_vm_operation_metadata.csv`

Dataset dimensions:

- VM observations: 2,069
- Numerical model features: 21
- Total feature columns including VM identifier: 22
- Metadata columns: 5
- Known anomaly-associated VMs: 4

Operation duration features:

- Spawn duration mean, maximum and measurement count.
- Build duration mean, maximum and measurement count.
- Destroy duration mean, maximum and measurement count.
- Network deallocation duration mean, maximum and measurement count.

Other features include log volume, component diversity, message statistics, pending-task count and VM lifecycle event counts.

Validation confirmed:
- No duplicate VM identifiers.
- No missing or infinite numerical values.
- No negative numerical values.
- Feature and metadata identifiers aligned.
- Scenario labels were consistent for all VMs.
- Metadata fields were excluded from model features.

### 4. Known VM Operational Pattern Analysis

Comparison of four known anomaly-associated VMs against the other 2,065 VMs:

| Operation | Other VM median | Known VM median |
|---|---:|---:|
| Spawn | 19.74 seconds | 36.54 seconds |
| Build | 20.54 seconds | 37.465 seconds |
| Destroy | 1.02 seconds | 1.02 seconds |
| Network deallocation | 0.47 seconds | 0.49 seconds |

The known anomaly-associated VMs had approximately 1.85 times the median spawn duration and 1.82 times the median build duration.

All four known VMs had spawn and build durations above the maximum observed among the other VMs.

### 5. Experimental Duration-Based Detection Rules

Reference thresholds were calculated using the other 2,065 VMs:

- Spawn 99th percentile: 21.532 seconds.
- Build 99th percentile: 22.384 seconds.

Two rules were evaluated:

OR rule:
Flag a VM when either spawn or build duration exceeds its threshold.

AND rule:
Flag a VM when both spawn and build durations exceed their thresholds.

Results:

| Rule | Other VMs flagged | Known VMs detected |
|---|---:|---:|
| OR | 22 | 4/4 |
| AND | 20 | 4/4 |

The AND rule is retained as a candidate experimental rule because it flagged fewer additional VMs while identifying all four known cases.

### 6. Additional Candidate Investigation

The AND rule identified 20 additional VMs:

- Normal scenario: 17
- Abnormal scenario: 3

These VMs exhibited moderately elevated provisioning durations.

Their operational patterns were generally consistent:
- Approximately 25 log records per VM.
- Three components.
- Two pending-task messages in most cases.
- Normal destroy durations.
- Normal network deallocation durations.

These candidates have not been independently verified as incidents and must not automatically be treated as false positives.

### 7. Original Log Context Investigation

Inspected:
- 100 records associated with the four known VMs.
- 501 records associated with the 20 additional candidates.

Both groups contained exclusively INFO-level records.

No matches were found for:
- Error
- Exception
- Failed
- Failure
- Timeout
- Timed out
- Retry
- Retrying
- Warning
- Traceback
- Refused

Both groups contained the same three main components:
- `nova.compute.manager`
- `nova.compute.claims`
- `nova.virt.libvirt.driver`

The observed distinction is primarily provisioning duration rather than explicit failure messages.

### 8. Day 4 Conclusions and Limitations

The per-VM spawn and build durations provide a promising exploratory anomaly signal.

The system-wide and VM-minute Isolation Forest models did not detect the known VM-associated observations in this dataset.

The duration-based AND rule identified all four known cases and 20 additional candidates. However, only four known cases are available, and the remaining VMs do not have independently verified incident labels.

Therefore:
- Do not report 100% general anomaly-detection accuracy.
- Do not classify all additional candidates as incidents.
- Do not consider the duration thresholds production-ready.
- Preserve both Isolation Forest models as baselines.
- Evaluate the duration rule on independent data before deployment.

Future work should investigate model combination, independent validation, and richer operational signals.
