"""
engine/metrics.py
Robust cluster-quality evaluation (production-safe)
"""

import numpy as np
from sklearn.metrics import (
    silhouette_score,
    davies_bouldin_score,
    calinski_harabasz_score
)


def compute_metrics(feature_matrix: np.ndarray, cluster_labels: np.ndarray) -> dict:
    try:
        labels = np.array(cluster_labels)

        # ---------------- REMOVE NOISE ----------------
        mask = labels != -1
        X = feature_matrix[mask]
        y = labels[mask]

        # ---------------- SAFETY CHECK ----------------
        unique_labels = set(y)

        if len(unique_labels) < 2:
            return _empty_metrics("Only one cluster")

        if len(X) < 5:
            return _empty_metrics("Too few samples")

        # ---------------- COMPUTE ----------------
        silhouette = silhouette_score(X, y)
        dbi = davies_bouldin_score(X, y)
        chi = calinski_harabasz_score(X, y)

        return {
            "silhouette": round(float(silhouette), 4),
            "davies_bouldin": round(float(dbi), 4),
            "calinski_harabasz": round(float(chi), 4),
        }

    except Exception as e:
        return _empty_metrics(str(e))


# ---------------- FALLBACK ----------------
def _empty_metrics(reason=""):
    return {
        "silhouette": None,
        "davies_bouldin": None,
        "calinski_harabasz": None,
        "note": reason
    }
