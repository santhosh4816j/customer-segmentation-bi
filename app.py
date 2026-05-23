from flask import Flask, request, jsonify, render_template
import pandas as pd

from preprocess import load_and_clean, compute_rfm, normalise_rfm
from engine.models import run_kmeans, run_ahp_weighted, run_hybrid_denoised

app = Flask(__name__)

# -------------------------------
# In-memory storage
# -------------------------------
DATA_STORE = {}


# -------------------------------
# Home Route
# -------------------------------
@app.route("/")
def home():
    return render_template("index.html")


# -------------------------------
# Upload CSV
# -------------------------------
@app.route("/upload", methods=["POST"])
def upload():
    try:
        file = request.files.get("file")

        if not file or file.filename.strip() == "":
            return jsonify({"status": "error", "message": "Invalid file"})

        # -------- PROCESS --------
        df = load_and_clean(file)
        rfm = compute_rfm(df)
        norm_rfm = normalise_rfm(rfm)

        # -------- STORE --------
        DATA_STORE.clear()
        DATA_STORE.update({
            "df": df,
            "rfm": rfm,
            "norm": norm_rfm
        })

        return jsonify({
            "status": "success",
            "message": "File uploaded successfully",
            "n_customers": int(rfm.shape[0]),
            "n_transactions": int(df.shape[0])
        })

    except Exception as e:
        return jsonify({"status": "error", "message": str(e)})


# -------------------------------
# Run Experiment
# -------------------------------
@app.route("/run_experiment", methods=["GET"])
def run_experiment():
    try:
        if "norm" not in DATA_STORE:
            return jsonify({"status": "error", "message": "Upload CSV first"})

        norm_rfm = DATA_STORE["norm"]
        rfm = DATA_STORE["rfm"]

        # -------- MODELS --------
        model_a = run_kmeans(norm_rfm)
        model_b = run_ahp_weighted(norm_rfm)
        model_c = run_hybrid_denoised(norm_rfm)

        labels = model_c["labels"]

        # -------------------------------
        # SEGMENT MAPPING
        # -------------------------------
        temp = rfm.copy().reset_index(drop=True)
        temp["cluster"] = labels

        valid_clusters = temp[temp["cluster"] != -1]

        cluster_order = (
            valid_clusters
            .groupby("cluster")["Monetary"]
            .mean()
            .sort_values(ascending=False)
        )

        segment_names = ["High Value", "Regular", "At Risk"]

        cluster_map = {}
        for i, (cluster_id, _) in enumerate(cluster_order.items()):
            if i < len(segment_names):
                cluster_map[cluster_id] = segment_names[i]

        temp["segment"] = temp["cluster"].map(cluster_map).fillna("Others")

        # -------------------------------
        # SEGMENT STATS
        # -------------------------------
        segments = temp["segment"].value_counts().to_dict()
        revenue = temp.groupby("segment")["Monetary"].sum().to_dict()
        total_revenue = float(sum(revenue.values()))

        # -------------------------------
        # SCATTER DATA (SAFE INDEXING)
        # -------------------------------
        scatter = []
        for idx, row in enumerate(norm_rfm.itertuples()):
            scatter.append({
                "Frequency": float(row.Frequency),
                "Monetary": float(row.Monetary),
                "cluster": int(labels[idx]),
                "is_outlier": int(labels[idx]) == -1
            })

        # -------------------------------
        # INSIGHTS
        # -------------------------------
        insights = [
            "High-value customers generate most of the revenue.",
            "Regular customers can be converted into premium users.",
            "At-risk customers require retention strategies."
        ]

        # -------------------------------
        # RESPONSE
        # -------------------------------
        return jsonify({
            "status": "success",

            "segments": segments,
            "revenue": revenue,
            "total_revenue": round(total_revenue, 2),

            "model_a": model_a,
            "model_b": model_b,
            "model_c": model_c,

            "scatter": scatter,
            "insights": insights
        })

    except Exception as e:
        return jsonify({"status": "error", "message": str(e)})


# -------------------------------
# RUN SERVER
# -------------------------------
if __name__ == "__main__":
    print("🚀 Server running at http://127.0.0.1:5000")
    app.run(debug=True)