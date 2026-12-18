"""Local performance/load lab: real loopback HTTP target, SQLite WAL store,
transactional outbox pipeline, load harness and capacity-review calculators.

This package has no cloud SDK, credential or cloud call. It executes locally
against a temporary SQLite database and a 127.0.0.1-only HTTP server.
"""

__all__ = [
    "capacity",
    "harness",
    "schema",
    "target",
]
