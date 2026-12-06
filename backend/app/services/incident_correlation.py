
import pandas as pd


class IncidentCorrelationService:
    """
    Correlates log messages, DBSCAN clusters and
    Isolation Forest anomaly predictions.
    """

    SEVERITY_LEVELS = ["WARNING", "ERROR", "CRITICAL"]

    def correlate(
        self,
        logs: pd.DataFrame,
        clusters: pd.DataFrame,
        predictions: pd.DataFrame,
    ) -> pd.DataFrame:

        required_logs = {
            "timestamp",
            "level",
            "component",
            "vm_id",
            "normalized_content",
        }

        required_clusters = {
            "template",
            "cluster_id",
        }

        required_predictions = {
            "window_start",
            "anomaly_prediction",
            "anomaly_score",
            "decision_score",
        }

        self._validate_columns(logs, required_logs, "logs")
        self._validate_columns(clusters, required_clusters, "clusters")
        self._validate_columns(
            predictions,
            required_predictions,
            "predictions",
        )

        if logs.empty or clusters.empty or predictions.empty:
            raise ValueError("Input datasets must not be empty")

        logs = logs.copy()
        clusters = clusters.copy()
        predictions = predictions.copy()

        # Parse timestamps
        logs["timestamp"] = pd.to_datetime(
            logs["timestamp"],
            errors="coerce",
        )

        predictions["window_start"] = pd.to_datetime(
            predictions["window_start"],
            errors="coerce",
        )

        if logs["timestamp"].isna().any():
            raise ValueError("Invalid log timestamps found")

        if predictions["window_start"].isna().any():
            raise ValueError("Invalid prediction timestamps found")

        # Build one-minute correlation windows
        logs["window_start"] = logs["timestamp"].dt.floor("min")

        # Normalize message templates using the same logic
        # used by the DBSCAN clustering engine.
        from backend.app.services.log_clustering import (
            LogTemplateClustering,
        )

        logs["template"] = logs["normalized_content"].apply(
            LogTemplateClustering.normalize_template
        )

        # Check that each template has one cluster assignment
        if clusters["template"].duplicated().any():
            raise ValueError("Duplicate templates found in cluster data")

        # Attach cluster assignments
        logs = logs.merge(
            clusters[["template", "cluster_id"]],
            on="template",
            how="left",
            validate="many_to_one",
        )

        logs["cluster_id"] = (
            logs["cluster_id"]
            .fillna(-1)
            .astype(int)
        )

        # Attach model predictions
        prediction_columns = [
            "window_start",
            "anomaly_prediction",
            "anomaly_score",
            "decision_score",
        ]

        if predictions["window_start"].duplicated().any():
            raise ValueError("Duplicate prediction windows found")

        logs = logs.merge(
            predictions[prediction_columns],
            on="window_start",
            how="left",
            validate="many_to_one",
            indicator=True,
        )

        unmatched = (logs["_merge"] != "both").sum()

        if unmatched:
            raise ValueError(
                f"{unmatched} log records have no prediction window"
            )

        logs = logs.drop(columns="_merge")

        # Normalize missing infrastructure identifiers
        logs["vm_id"] = (
            logs["vm_id"]
            .astype("string")
            .fillna("unknown")
        )

        logs["component"] = (
            logs["component"]
            .fillna("unknown")
            .astype(str)
        )

        logs["level"] = (
            logs["level"]
            .fillna("UNKNOWN")
            .astype(str)
            .str.upper()
        )

        # Do not merge unrelated DBSCAN noise messages together.
        logs["cluster_key"] = logs["cluster_id"].astype(str)

        noise_mask = logs["cluster_id"] == -1

        logs.loc[noise_mask, "cluster_key"] = (
            "noise:" + logs.loc[noise_mask, "template"]
        )

        # Retain records with at least one investigation signal:
        # 1. Isolation Forest anomaly window
        # 2. WARNING, ERROR or CRITICAL severity
        candidate_mask = (
            (logs["anomaly_prediction"] == -1)
            | logs["level"].isin(self.SEVERITY_LEVELS)
        )

        candidates = logs.loc[candidate_mask].copy()

        if candidates.empty:
            return pd.DataFrame()

        # Group related records by time, component, VM and cluster.
        group_columns = [
            "window_start",
            "component",
            "vm_id",
            "cluster_key",
        ]

        results = (
            candidates.groupby(
                group_columns,
                dropna=False,
                sort=True,
            )
            .agg(
                cluster_id=("cluster_id", "first"),
                log_count=("level", "size"),
                warning_count=(
                    "level",
                    lambda values: values.eq("WARNING").sum(),
                ),
                error_count=(
                    "level",
                    lambda values: values.eq("ERROR").sum(),
                ),
                critical_count=(
                    "level",
                    lambda values: values.eq("CRITICAL").sum(),
                ),
                unique_templates=("template", "nunique"),
                sample_template=("template", "first"),
                sample_message=("normalized_content", "first"),
                anomaly_prediction=("anomaly_prediction", "first"),
                anomaly_score=("anomaly_score", "first"),
                decision_score=("decision_score", "first"),
            )
            .reset_index()
        )

        results["isolation_forest_flag"] = (
            results["anomaly_prediction"] == -1
        )

        # Explain why each record was selected.
        def build_reasons(row):

            reasons = []

            if row["isolation_forest_flag"]:
                reasons.append(
                    "Isolation Forest flagged the time window"
                )

            if row["warning_count"] > 0:
                reasons.append(
                    f"{row['warning_count']} WARNING messages"
                )

            if row["error_count"] > 0:
                reasons.append(
                    f"{row['error_count']} ERROR messages"
                )

            if row["critical_count"] > 0:
                reasons.append(
                    f"{row['critical_count']} CRITICAL messages"
                )

            return "; ".join(reasons)

        results["evidence"] = results.apply(
            build_reasons,
            axis=1,
        )

        # Priority is an investigation heuristic, not a
        # calibrated probability of a real incident.
        def determine_priority(row):

            if (
                row["critical_count"] > 0
                or row["error_count"] > 0
            ):
                return "HIGH"

            if (
                row["warning_count"] > 0
                and row["isolation_forest_flag"]
            ):
                return "HIGH"

            if row["warning_count"] > 0:
                return "MEDIUM"

            return "REVIEW"

        results["priority"] = results.apply(
            determine_priority,
            axis=1,
        )

        results["candidate_status"] = (
            "investigation_candidate"
        )

        results = results.sort_values(
            ["window_start", "priority"],
            ascending=[True, True],
        ).reset_index(drop=True)

        results.insert(
            0,
            "candidate_id",
            [
                f"OPS-{index + 1:05d}"
                for index in range(len(results))
            ],
        )

        return results

    @staticmethod
    def _validate_columns(data, required, dataset_name):

        missing = required - set(data.columns)

        if missing:
            raise ValueError(
                f"{dataset_name} missing columns: {sorted(missing)}"
            )
