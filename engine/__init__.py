"""
engine/__init__.py
==================
Package initialiser - exposes the three clustering models and the
shared metric utility for convenient top-level imports.
"""
from .models import run_kmeans, run_ahp_weighted, run_hybrid_denoised  # noqa
from .metrics import compute_metrics  # noqa
