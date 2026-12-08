"""Prometheus metrics. They live in the process memory of each replica."""
from prometheus_client import Counter, Histogram

REQUESTS = Counter(
    "http_requests_total",
    "Total HTTP requests",
    ["method", "path", "status"],
)

LATENCY = Histogram(
    "http_request_duration_seconds",
    "HTTP request latency in seconds",
    ["path"],
)

PASSWORD_CHECKS = Counter(
    "password_checks_total",
    "Password checks by result label",
    ["label"],
)

# Create every label up front so all three series show up as 0 before the first check.
for _label in ("weak", "medium", "strong"):
    PASSWORD_CHECKS.labels(label=_label)
