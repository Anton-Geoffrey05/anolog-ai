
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

OUTPUT_DIR = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "openstack"
)

FEATURE_OUTPUT = OUTPUT_DIR / "openstack_vm_features.csv"
METADATA_OUTPUT = OUTPUT_DIR / "openstack_vm_metadata.csv"


def load_data():

    df = pd.read_csv(
        INPUT_PATH,
        dtype={
            "vm_id": "string",
            "lifecycle_event": "string",
        },
        low_memory=False,
    )

    df["timestamp"] = pd.to_datetime(df["timestamp"])

    # Retain only records associated with a VM.
    df = df[df["vm_id"].notna()].copy()

    df["window_start"] = df["timestamp"].dt.floor("min")

    return df


def create_event_indicators(df):

    for level in ["INFO", "WARNING", "ERROR", "CRITICAL"]:

        df[f"is_{level.lower()}"] = (
            df["level"].eq(level).astype(int)
        )

    df["is_http_request"] = (
        df["http_method"].notna().astype(int)
    )

    df["is_http_4xx"] = (
        df["http_status"].between(400, 499).astype(int)
    )

    df["is_http_5xx"] = (
        df["http_status"].between(500, 599).astype(int)
    )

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


def aggregate_vm_features(df):

    grouped = df.groupby(
        ["window_start", "vm_id"],
        sort=True,
    )

    features = grouped.agg(
        total_logs=("timestamp", "size"),

        info_count=("is_info", "sum"),
        warning_count=("is_warning", "sum"),
        error_count=("is_error", "sum"),
        critical_count=("is_critical", "sum"),

        http_request_count=("is_http_request", "sum"),
        http_4xx_count=("is_http_4xx", "sum"),
        http_5xx_count=("is_http_5xx", "sum"),

        response_time_mean=("response_time", "mean"),
        response_time_max=("response_time", "max"),
        response_time_std=("response_time", "std"),

        vm_started_count=("lifecycle_vm_started", "sum"),
        vm_stopped_count=("lifecycle_vm_stopped", "sum"),
        vm_paused_count=("lifecycle_vm_paused", "sum"),
        vm_resumed_count=("lifecycle_vm_resumed", "sum"),

        unique_components=("component", "nunique"),
        unique_request_ids=("request_id", "nunique"),

        avg_content_length=("content_length", "mean"),
        avg_word_count=("word_count", "mean"),
    )

    metadata = grouped.agg(
        dataset_class=("dataset_class", "first"),
        known_anomaly_vm_records=("is_known_anomaly_vm", "sum"),
        source_file_count=("source_file", "nunique"),
    )

    # Create ratios.
    features["http_request_ratio"] = (
        features["http_request_count"]
        / features["total_logs"]
    )

    features["http_4xx_ratio"] = (
        features["http_4xx_count"]
        / features["http_request_count"].replace(0, float("nan"))
    ).fillna(0)

    # Replace missing response-time statistics with zero.
    response_columns = [
        "response_time_mean",
        "response_time_max",
        "response_time_std",
    ]

    features[response_columns] = (
        features[response_columns].fillna(0)
    )

    # Retain evaluation metadata separately.
    return features.reset_index(), metadata.reset_index()


def main():

    print("Loading VM-associated log records...")

    df = load_data()

    print("VM-associated records:", len(df))
    print("Unique VM identifiers:", df["vm_id"].nunique())

    print("\nCreating event indicators...")

    df = create_event_indicators(df)

    print("\nAggregating VM-level one-minute features...")

    features, metadata = aggregate_vm_features(df)

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    features.to_csv(FEATURE_OUTPUT, index=False)
    metadata.to_csv(METADATA_OUTPUT, index=False)

    print("\n========== VM FEATURE ENGINEERING RESULTS ==========")

    print("VM-minute observations:", len(features))
    print("Feature columns:", len(features.columns))
    print("Metadata columns:", len(metadata.columns))

    print("\nKnown anomaly VM associations:")
    print(metadata["known_anomaly_vm_records"].sum())

    print("\nDataset scenario distribution:")
    print(metadata["dataset_class"].value_counts())

    print("\nNumber of VMs represented:")
    print(features["vm_id"].nunique())

    print("\nSample VM feature records:")
    print(features.head(5).to_string(index=False))

    print("\nFeature output:")
    print(FEATURE_OUTPUT)

    print("\nMetadata output:")
    print(METADATA_OUTPUT)

    print("\nVM feature engineering completed successfully.")


if __name__ == "__main__":
    main()
