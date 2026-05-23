import numpy as np
import pandas as pd
from sklearn.preprocessing import MinMaxScaler

REQUIRED_COLUMNS = {"CustomerID", "InvoiceNo", "InvoiceDate", "Quantity", "UnitPrice"}


# ---------------- LOAD & CLEAN ----------------
def load_and_clean(filepath: str) -> pd.DataFrame:
    try:
        df = pd.read_csv(filepath, encoding="ISO-8859-1")

        # Check required columns
        missing = REQUIRED_COLUMNS - set(df.columns)
        if missing:
            raise ValueError(f"Missing columns: {missing}")

        # Drop invalid rows
        df = df.dropna(subset=["CustomerID"]).copy()

        # Remove cancelled orders
        df = df[~df["InvoiceNo"].astype(str).str.startswith("C")]

        # Remove invalid values
        df = df[(df["Quantity"] > 0) & (df["UnitPrice"] > 0)]

        # Convert types
        df["CustomerID"] = df["CustomerID"].astype(int)

        # ✅ FIXED DATE PARSING
        df["InvoiceDate"] = pd.to_datetime(
            df["InvoiceDate"],
            errors="coerce"   # <-- IMPORTANT
        )

        # Drop rows where date failed
        df = df.dropna(subset=["InvoiceDate"])

        # Revenue
        df["Revenue"] = df["Quantity"] * df["UnitPrice"]

        if df.empty:
            raise ValueError("Dataset empty after cleaning")

        return df

    except Exception as e:
        raise ValueError(f"Data cleaning failed: {str(e)}")


# ---------------- RFM ----------------
def compute_rfm(df: pd.DataFrame) -> pd.DataFrame:
    try:
        snapshot_date = df["InvoiceDate"].max() + pd.Timedelta(days=1)

        rfm = (
            df.groupby("CustomerID")
            .agg(
                Recency=("InvoiceDate", lambda x: (snapshot_date - x.max()).days),
                Frequency=("InvoiceNo", "nunique"),
                Monetary=("Revenue", "sum"),
            )
            .reset_index()
        )

        if rfm.empty:
            raise ValueError("RFM computation failed")

        return rfm

    except Exception as e:
        raise ValueError(f"RFM error: {str(e)}")


# ---------------- NORMALIZE ----------------
def normalise_rfm(rfm: pd.DataFrame) -> pd.DataFrame:
    try:
        features = ["Recency", "Frequency", "Monetary"]

        df = rfm.copy()

        # Log transform
        df[features] = np.log1p(df[features])

        # Scale
        scaler = MinMaxScaler()
        df[features] = scaler.fit_transform(df[features])

        # Reverse recency (lower is better)
        df["Recency"] = 1 - df["Recency"]

        return df

    except Exception as e:
        raise ValueError(f"Normalization error: {str(e)}")
