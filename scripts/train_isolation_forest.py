
from pathlib import Path

import joblib
import pandas as pd

from sklearn.ensemble import IsolationForest


PROJECT_ROOT = Path(__file__).resolve().parents[1]

FEATURE_PATH = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "openstack"
    / "openstack_model_features.csv"
)

METADATA_PATH = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "openstack"
    / "openstack_model_metadata.csv"
)

MODEL_DIR = PROJECT_ROOT / "models"
MODEL_PATH = MODEL_DIR / "isolation_forest.joblib"

OUTPUT_PATH = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "openstack"
    / "openstack_anomaly_predictions.csv"
)


def main():

    print("Loading model features and metadata...")

    X = pd.read_csv(FEATURE_PATH)
    metadata = pd.read_csv(METADATA_PATH)

    if len(X) != len(metadata):
        raise ValueError(
            "Feature and metadata row counts do not match."
        )

    print("Training records:", len(X))
    print("Input features:", len(X.columns))

    print("\nInitializing Isolation Forest...")

    model = IsolationForest(
        n_estimators=200,
        contamination=0.05,
        max_samples="auto",
        max_features=1.0,
        random_state=42,
        n_jobs=-1,
    )

    print("\nTraining model...")

    model.fit(X)

    print("Model training completed.")

    print("\nGenerating predictions...")

    predictions = model.predict(X)

    # sklearn score_samples: lower means more anomalous.
    # Negate it so that higher scores mean more anomalous.
    anomaly_scores = -model.score_samples(X)

    decision_scores = model.decision_function(X)

    results = metadata.copy()

    results["anomaly_prediction"] = predictions
    results["anomaly_score"] = anomaly_scores
    results["decision_score"] = decision_scores

    results["anomaly_status"] = results[
        "anomaly_prediction"
    ].map({
        1: "Normal",
        -1: "Anomaly",
    })

    # Save trained model.
    MODEL_DIR.mkdir(parents=True, exist_ok=True)

    joblib.dump(model, MODEL_PATH)

    # Save predictions and evaluation metadata.
    results.to_csv(OUTPUT_PATH, index=False)

    # Display results.
    anomaly_count = (predictions == -1).sum()
    normal_count = (predictions == 1).sum()

    print("\n========== ISOLATION FOREST RESULTS ==========")

    print("Total observations:", len(predictions))
    print("Normal observations:", normal_count)
    print("Anomalous observations:", anomaly_count)

    print(
        "Detected anomaly percentage:",
        round(anomaly_count / len(predictions) * 100, 2),
        "%",
    )

    print("\nPrediction distribution:")
    print(results["anomaly_status"].value_counts())

    print("\nAnomaly predictions by dataset scenario:")

    print(
        pd.crosstab(
            results["dataset_class"],
            results["anomaly_status"],
        )
    )

    print("\nTop 10 suspicious time windows:")

    suspicious = results.sort_values(
        by="anomaly_score",
        ascending=False,
    )

    print(
        suspicious[
            [
                "window_start",
                "dataset_class",
                "anomaly_status",
                "anomaly_score",
                "decision_score",
                "known_anomaly_vm_records",
            ]
        ].head(10).to_string(index=False)
    )

    print("\nSaved trained model:")
    print(MODEL_PATH)

    print("\nSaved predictions:")
    print(OUTPUT_PATH)

    print("\nIsolation Forest training completed successfully.")


if __name__ == "__main__":
    main()
