# Hybrid Denoised Clustering Framework
## IEEE Research-Grade Customer Segmentation Application

> **Novel Contribution**: A three-model ablation study combining AHP-Weighted RFM feature scoring, DBSCAN noise removal, and K-Means clustering for retail customer segmentation.

---

## Project Structure

```
customer_segmentation/
├── app.py                  # Flask backend (API endpoints)
├── preprocess.py           # Data cleaning + RFM + normalisation
├── engine/
│   ├── __init__.py
│   ├── models.py           # Model A, B, C implementations
│   └── metrics.py          # Silhouette, DBI, CHI computation
├── templates/
│   └── index.html          # Dark-theme research dashboard
├── static/
│   └── js/
│       └── main.js         # Chart.js frontend controller
├── requirements.txt
└── setup_project.py        # Auto-scaffold script
```

---

## Models

| Model | Description |
|-------|-------------|
| **A — Baseline K-Means** | Standard K-Means (k=3) on normalised RFM |
| **B — AHP-Weighted** | AHP composite score (R:0.15, F:0.35, M:0.50) → quantile bins |
| **C — Hybrid Denoised** | DBSCAN outlier removal → K-Means on clean data (**Novel**) |

---

## Quick Start

```bash
pip install -r requirements.txt
python app.py
# Visit http://localhost:5000
```

Upload the **UCI Online Retail Dataset** CSV (ISO-8859-1 encoded).

---

## Evaluation Metrics

- **Silhouette Score** — Higher is better [−1, 1]
- **Davies-Bouldin Index** — Lower is better [0, ∞)
- **Calinski-Harabasz Index** — Higher is better [0, ∞)

---

## AHP Consistency

Pairwise comparison matrix CR = **0.037 < 0.10** ✓ (Saaty, 1980)

---

## References

- Saaty, T. L. (1980). *The Analytic Hierarchy Process*. McGraw-Hill.
- Ester, M. et al. (1996). *A density-based algorithm for discovering clusters*. KDD-96.
- Hughes, A. M. (1994). *Strategic Database Marketing*. Probus.
- Rousseeuw, P. J. (1987). *Silhouettes: a graphical aid*. JCAM.
