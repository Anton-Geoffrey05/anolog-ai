
from pathlib import Path

import joblib
import numpy as np
import pandas as pd


class AnomalyDetectionService:
    """
    Reusable anomaly detection service.

    Supports:
    1. System-wide Isolation Forest
    2. VM-level Isolation Forest
    """

    def __init__(self, model_dir: Path | None = None):

        project_root = Path(__file__).resolve().parents[3]

        self.model_dir = model_dir or project_root / "models"

        self._models = {}

        self.model_files = {
            "system": "isolation_forest.joblib",
            "vm": "vm_isolation_forest.joblib",
        }

    def _load_model(self, model_type: str):

        if model_type not in self.model_files:
            raise ValueError(
                f"Unsupported model type: {model_type}"
            )

        if model_type not in self._models:

            model_path = (
                self.model_dir / self.model_files[model_type]
            )

            if not model_path.exists():
                raise FileNotFoundError(
                    f"Model not found: {model_path}"
                )

            self._models[model_type] = joblib.load(model_path)

        return self._models[model_type]

    def _prepare_features(
        self,
        data: pd.DataFrame,
        model
    ) -> pd.DataFrame:

        if not isinstance(data, pd.DataFrame):
            raise TypeError("Input must be a Pandas DataFrame")

        if data.empty:
            raise ValueError("Input dataset is empty")

        required_features = list(model.feature_names_in_)

        missing_features = [
            feature
            for feature in required_features
            if feature not in data.columns
        ]

        if missing_features:
            raise ValueError(
                f"Missing model features: {missing_features}"
            )

        # Select only model features in their original training order.
        features = data.loc[:, required_features].copy()

        for column in required_features:
            features[column] = pd.to_numeric(
                features[column],
                errors="raise"
            )

        values = features.to_numpy(dtype=float)

        if not np.isfinite(values).all():
            raise ValueError(
                "Input contains missing or infinite numerical values"
            )

        return features

    def _predict(
        self,
        data: pd.DataFrame,
        model_type: str
    ) -> pd.DataFrame:

        model = self._load_model(model_type)

        features = self._prepare_features(data, model)

        predictions = model.predict(features)

        decision_scores = model.decision_function(features)

        anomaly_scores = -model.score_samples(features)

        results = data.copy()

        results["anomaly_prediction"] = predictions

        results["anomaly_score"] = anomaly_scores

        results["decision_score"] = decision_scores

        results["anomaly_status"] = np.where(
            predictions == -1,
            "anomaly",
            "normal"
        )

        return results

    def predict_system_windows(
        self,
        data: pd.DataFrame
    ) -> pd.DataFrame:

        return self._predict(data, "system")

    def predict_vm_windows(
        self,
        data: pd.DataFrame
    ) -> pd.DataFrame:

        return self._predict(data, "vm")
