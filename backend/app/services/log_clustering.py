
import re

import pandas as pd

from sklearn.cluster import DBSCAN
from sklearn.feature_extraction.text import TfidfVectorizer


class LogTemplateClustering:
    """
    Groups similar log message templates using TF-IDF and DBSCAN.
    """

    def __init__(
        self,
        eps: float = 0.35,
        min_samples: int = 2,
    ):
        self.eps = eps
        self.min_samples = min_samples
        self.vectorizer = None
        self.model = None

    @staticmethod
    def normalize_template(message):

        if pd.isna(message):
            return ""

        message = str(message).lower()

        # Replace standard UUIDs
        message = re.sub(
            r"\b[0-9a-f]{8}-(?:[0-9a-f]{4}-){3}[0-9a-f]{12}\b",
            "<UUID>",
            message,
        )

        # Replace long hexadecimal identifiers and hashes
        message = re.sub(
            r"\b[0-9a-f]{32,40}\b",
            "<ID>",
            message,
        )

        # Replace IP addresses
        message = re.sub(
            r"\b(?:\d{1,3}\.){3}\d{1,3}\b",
            "<IP>",
            message,
        )

        # Preserve HTTP status as a meaningful field
        message = re.sub(
            r"status:\s*\d{3}",
            "status <STATUS>",
            message,
        )

        # Replace remaining numerical values
        message = re.sub(
            r"\b\d+(?:\.\d+)?\b",
            "<NUM>",
            message,
        )

        return re.sub(r"\s+", " ", message).strip()

    @staticmethod
    def _most_common(series):

        values = series.dropna().mode()

        return values.iloc[0] if not values.empty else "unknown"

    def fit_predict(self, logs: pd.DataFrame) -> pd.DataFrame:

        required = {
            "normalized_content",
            "level",
            "component",
        }

        missing = required - set(logs.columns)

        if missing:
            raise ValueError(
                f"Missing required columns: {sorted(missing)}"
            )

        if logs.empty:
            raise ValueError("Log dataset is empty")

        working = logs[
            ["normalized_content", "level", "component"]
        ].copy()

        # Generate corrected message templates
        working["template"] = working[
            "normalized_content"
        ].apply(self.normalize_template)

        working = working[working["template"] != ""]

        if working.empty:
            raise ValueError("No valid log templates found")

        # Aggregate repeated templates
        templates = (
            working.groupby("template", sort=False)
            .agg(
                frequency=("template", "size"),
                dominant_level=("level", self._most_common),
                dominant_component=("component", self._most_common),
            )
            .reset_index()
        )

        # Convert templates into TF-IDF vectors
        self.vectorizer = TfidfVectorizer(
            stop_words="english",
            ngram_range=(1, 2),
            min_df=2,
            max_df=0.95,
            max_features=20000,
            sublinear_tf=True,
        )

        vectors = self.vectorizer.fit_transform(
            templates["template"]
        )

        # Cluster using cosine distance
        self.model = DBSCAN(
            eps=self.eps,
            min_samples=self.min_samples,
            metric="cosine",
            algorithm="brute",
            n_jobs=-1,
        )

        templates["cluster_id"] = self.model.fit_predict(vectors)

        templates["is_noise"] = (
            templates["cluster_id"] == -1
        )

        return templates
