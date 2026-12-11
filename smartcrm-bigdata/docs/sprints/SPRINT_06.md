# Sprint 06 — Machine Learning and MLflow

Status: **BLOCKED_EXTERNAL**

Acceptance criteria: leak-free features, Spark MLlib K-Means selection, business interpretation and MLflow tracking.

The Spark MLlib job is implemented in `machine_learning/train_rfm.py`. Its real run stopped at import because NumPy is absent from the current image. A verified offline wheel path is implemented; download is currently blocked by outbound socket policy. No scikit-learn substitute and no TLS bypass were used.

