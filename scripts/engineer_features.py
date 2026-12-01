
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]

INPUT_PATH = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "openstack"
    / "openstack_preprocessed.csv"
)

OUTPUT_PATH = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "openstack"
    / "openstack_minute_features.csv"
)


def load_data():
    """Load and prepare the preprocessed OpenStack logs."""

    df = pd.read_csv(
        INPUT_PATH,
        dtype={
            "vm_id": "string",
            "lifecycle_event": "string",
        },
        low_memory=False,
    )

    df["timestamp"] = pd.to_datetime(df["timestamp"])

    return df


def create_event_indicators(df):
    """Create numerical indicators from individual log events."""

    df["window_start"] = df["timestamp"].dt.floor("min")

    # Severity counts
    for level in ["INFO", "WARNING", "ERROR", "CRITICAL"]:
        df[f"is_{level.lower()}"] = (
            df["level"].eq(level).astype(int)
        )

    # HTTP indicators
    df["is_http_request"] = (
        df["http_method"].notna().astype(int)
    )

    df["is_http_4xx"] = (
        df["http_status"].between(400, 499).astype(int)
    )

    df["is_http_5xx"] = (
        df["http_status"].between(500, 599).astype(int)
    )

    # VM lifecycle indicators
    lifecycle_events = [
        "VM Started",
        "VM Stopped",
        "VM Paused",
        "VM Resumed",
    ]

    for event in lifecycle_events:
        column_name = (
            "lifecycle_" + event.lower().replace(" ", "_")
        )

        df[column_name] = (
            df["lifecycle_event"]
            .eq(event)
            .fillna(False)
            .astype(int)
        )

    return df


def aggregate_features(df):
    """Aggregate individual logs into active one-minute windows."""

    grouped = df.groupby("window_start")

    features = grouped.agg(
        total_logs=("timestamp", "size"),

        info_count=("is_info", "sum"),
        warning_count=("is_warning", "sum"),
        error_count=("is_error", "sum"),
        critical_count=("is_critical", "sum"),

        http_request_count=("is_http_request", "sum"),
        http_4xx_count=("is_http_4xx", "sum"),
        http_5xx_count=("is_http_5xx", "sum"),

        response_time_count=("response_time", "count"),
        response_time_mean=("response_time", "mean"),
        response_time_max=("response_time", "max"),
        response_time_std=("response_time", "std"),

        vm_started_count=("lifecycle_vm_started", "sum"),
        vm_stopped_count=("lifecycle_vm_stopped", "sum"),
        vm_paused_count=("lifecycle_vm_paused", "sum"),
        vm_resumed_count=("lifecycle_vm_resumed", "sum"),

        unique_components=("component", "nunique"),
        unique_vm_ids=("vm_id", "nunique"),
        unique_request_ids=("request_id", "nunique"),

        avg_content_length=("content_length", "mean"),
        avg_word_count=("word_count", "mean"),
    )

    # Preserve scenario labels for evaluation only.
    labels = grouped.agg(
        dataset_class=("dataset_class", "first"),
        dataset_class_count=("dataset_class", "nunique"),
        known_anomaly_vm_records=("is_known_anomaly_vm", "sum"),
    )

    labels.loc[
        labels["dataset_class_count"] > 1,
        "dataset_class"
    ] = "mixed"

    features = features.join(
        labels[["dataset_class", "known_anomaly_vm_records"]]
    )

    # A window without response-time observations has no measurable
    # response-time statistics. Use zero for these feature values.
    response_columns = [
        "response_time_mean",
        "response_time_max",
        "response_time_std",
    ]

    features[response_columns] = (
        features[response_columns].fillna(0)
    )

    return features.reset_index()


def main():
    print("Loading preprocessed dataset...")

    df = load_data()

    print("Input records:", len(df))

    print("\nCreating event indicators...")

    df = create_event_indicators(df)

    print("Aggregating one-minute features...")

    features = aggregate_features(df)

    OUTPUT_PATH.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    features.to_csv(OUTPUT_PATH, index=False)

    print("\n========== FEATURE ENGINEERING RESULTS ==========")

    print("Total feature records:", len(features))
    print("Total columns:", len(features.columns))

    print("\nDataset class distribution:")
    print(features["dataset_class"].value_counts(dropna=False))

    print("\nMixed-label windows:")
    print((features["dataset_class"] == "mixed").sum())

    print("\nKnown anomaly VM associations:")
    print(features["known_anomaly_vm_records"].sum())

    print("\nFeature columns:")
    print(features.columns.tolist())

    print("\nSample feature records:")
    print(features.head(5).to_string(index=False))

    print("\nSaved feature dataset to:")
    print(OUTPUT_PATH)

    print("\nFeature engineering completed successfully.")


if __name__ == "__main__":
    main()
