
from pathlib import Path

import joblib
import pandas as pd

from sklearn.ensemble import IsolationForest


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "data" / "processed" / "openstack"
MODEL_DIR = PROJECT_ROOT / "models"

FEATURES_PATH = DATA_DIR / "openstack_vm_features.csv"
METADATA_PATH = DATA_DIR / "openstack_vm_metadata.csv"

MODEL_PATH = MODEL_DIR / "vm_isolation_forest.joblib"
PREDICTIONS_PATH = DATA_DIR / "openstack_vm_anomaly_predictions.csv"

MODEL_DIR.mkdir(parents=True, exist_ok=True)

print("Loading VM-level datasets...")

features = pd.read_csv(FEATURES_PATH)
metadata = pd.read_csv(METADATA_PATH)

# Explicitly select numerical model inputs.
excluded_columns = {"window_start", "vm_id"}

feature_columns = [
    column
    for column in features.columns
    if column not in excluded_columns
]

X = features[feature_columns].copy()

print("Observations:", len(X))
print("Model features:", len(feature_columns))
print("Feature names:")
for column in feature_columns:
    print("-", column)

# Train the unsupervised Isolation Forest.
print("\nTraining VM-level Isolation Forest...")

model = IsolationForest(
    n_estimators=200,
    contamination=0.05,
    max_samples="auto",
    max_features=1.0,
    random_state=42,
    n_jobs=-1,
)

model.fit(X)

# Predict: 1 = normal, -1 = anomaly.
predictions = model.predict(X)

# Higher anomaly score means more unusual.
anomaly_scores = -model.score_samples(X)

# Combine original features, metadata and predictions.
results = features.copy()

metadata_columns = [
    column
    for column in metadata.columns
    if column not in {"window_start", "vm_id"}
]

for column in metadata_columns:
    results[column] = metadata[column].values

results["prediction"] = predictions
results["anomaly_score"] = anomaly_scores
results["prediction_label"] = results["prediction"].map({
    1: "Normal",
    -1: "Anomaly",
})

# Save model and predictions.
joblib.dump(model, MODEL_PATH)
results.to_csv(PREDICTIONS_PATH, index=False)

# Display training results.
normal_count = int((predictions == 1).sum())
anomaly_count = int((predictions == -1).sum())

print("\n========== VM MODEL TRAINING RESULTS ==========")
print("Total VM-minute observations:", len(X))
print("Normal observations:", normal_count)
print("Anomalous observations:", anomaly_count)
print(
    "Detected anomaly percentage:",
    round((anomaly_count / len(X)) * 100, 2),
    "%",
)

print("\nPrediction distribution:")
print(results["prediction_label"].value_counts())

print("\nScenario versus prediction:")
print(
    pd.crosstab(
        results["dataset_class"],
        results["prediction_label"],
    )
)

print("\nKnown anomaly VM association analysis:")
known_rows = results[
    results["known_anomaly_vm_records"] > 0
]

print("VM-minute observations containing known associations:",
      len(known_rows))
print("Known anomaly VM records:",
      int(known_rows["known_anomaly_vm_records"].sum()))

print("\nPredictions for known association observations:")
print(known_rows["prediction_label"].value_counts())

print("\nTop 10 suspicious VM-minute observations:")
top_anomalies = results[
    results["prediction"] == -1
].sort_values(
    "anomaly_score",
    ascending=False,
)

display_columns = [
    "window_start",
    "vm_id",
    "total_logs",
    "warning_count",
    "error_count",
    "critical_count",
    "response_time_mean",
    "response_time_max",
    "known_anomaly_vm_records",
    "anomaly_score",
]

print(top_anomalies[display_columns].head(10).to_string(index=False))

print("\nModel saved:", MODEL_PATH)
print("Predictions saved:", PREDICTIONS_PATH)

print("\nVM-level Isolation Forest training completed.")
