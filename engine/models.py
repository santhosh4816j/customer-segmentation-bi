import numpy as np
import pandas as pd
from sklearn.cluster import KMeans, DBSCAN
from sklearn.neighbors import NearestNeighbors
from .metrics import compute_metrics


# ---------------- CONFIG ----------------
RANDOM_STATE = 42
N_CLUSTERS = 3
AHP_WEIGHTS = np.array([0.15, 0.35, 0.50])
DBSCAN_MIN_SAMPLES = 4


# ---------------- EPS DETECTION ----------------
def _compute_eps(X: np.ndarray, min_samples: int) -> float:
    nbrs = NearestNeighbors(n_neighbors=min_samples)
    nbrs.fit(X)

    distances, _ = nbrs.kneighbors(X)
    k_dist = np.sort(distances[:, -1])

    eps = np.percentile(k_dist, 85)
    return float(np.clip(eps, 0.03, 0.7))


# ---------------- COMMON FUNCTION ----------------
def _cluster_summary(labels):
    unique, counts = np.unique(labels, return_counts=True)
    return {f"Cluster {int(u)}": int(c) for u, c in zip(unique, counts)}


# ---------------- MODEL A ----------------
def run_kmeans(df: pd.DataFrame) -> dict:
    X = df[["Recency", "Frequency", "Monetary"]].values

    model = KMeans(
        n_clusters=N_CLUSTERS,
        random_state=RANDOM_STATE,
        n_init=10
    )

    labels = model.fit_predict(X)

    return {
        "model_name": "Model A: K-Means",
        "labels": labels.tolist(),
        "cluster_counts": _cluster_summary(labels),
        "metrics": compute_metrics(X, labels),
        "noise_removed": 0
    }


# ---------------- MODEL B ----------------
def run_ahp_weighted(df: pd.DataFrame) -> dict:
    X = df[["Recency", "Frequency", "Monetary"]].values

    weighted_X = X * AHP_WEIGHTS

    model = KMeans(
        n_clusters=N_CLUSTERS,
        random_state=RANDOM_STATE,
        n_init=10
    )

    labels = model.fit_predict(weighted_X)

    return {
        "model_name": "Model B: AHP Weighted",
        "labels": labels.tolist(),
        "cluster_counts": _cluster_summary(labels),
        "metrics": compute_metrics(weighted_X, labels),
        "noise_removed": 0,
        "weights": AHP_WEIGHTS.tolist()
    }


# ---------------- MODEL C ----------------
def run_hybrid_denoised(df: pd.DataFrame) -> dict:
    X = df[["Recency", "Frequency", "Monetary"]].values
    n_total = len(X)

    # -------- DBSCAN --------
    eps = _compute_eps(X, DBSCAN_MIN_SAMPLES)
    db = DBSCAN(eps=eps, min_samples=DBSCAN_MIN_SAMPLES)

    db_labels = db.fit_predict(X)
    core_mask = db_labels != -1

    noise_count = int(np.sum(~core_mask))

    # -------- FALLBACK --------
    if np.sum(core_mask) < N_CLUSTERS:
        core_mask = np.ones(n_total, dtype=bool)
        noise_count = 0
        method = "Fallback (no noise removal)"
    else:
        method = f"DBSCAN (eps={round(eps, 3)})"

    # -------- KMEANS --------
    clean_X = X[core_mask]

    kmeans = KMeans(
        n_clusters=N_CLUSTERS,
        random_state=RANDOM_STATE,
        n_init=10
    )

    clean_labels = kmeans.fit_predict(clean_X)

    # -------- MAP BACK --------
    full_labels = np.full(n_total, -1)
    full_labels[core_mask] = clean_labels

    return {
        "model_name": "Model C: Hybrid Denoised",
        "labels": full_labels.tolist(),
        "cluster_counts": _cluster_summary(clean_labels),
        "metrics": compute_metrics(clean_X, clean_labels),
        "noise_removed": noise_count,
        "noise_ratio": round(noise_count / n_total, 4),
        "dbscan_eps": round(eps, 4),
        "outlier_method": method
    }