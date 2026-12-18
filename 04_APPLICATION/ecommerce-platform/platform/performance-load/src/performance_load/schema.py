"""SQLite schema, indexes and real query-plan checks for the local load lab.

SQLite is a real embedded database used as the local dependency for repeatable
CRUD and outbox-pipeline load experiments. PostgreSQL/DynamoDB/Kafka cloud-lab
procedures are documented separately and are NOT EXECUTED by this local lab.
"""

from __future__ import annotations

import sqlite3

SCHEMA_STATEMENTS = [
    """
    CREATE TABLE IF NOT EXISTS products (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      sku TEXT NOT NULL UNIQUE,
      name TEXT NOT NULL,
      price_cents INTEGER NOT NULL CHECK (price_cents >= 0),
      status TEXT NOT NULL DEFAULT 'ACTIVE',
      version INTEGER NOT NULL DEFAULT 1,
      created_at TEXT NOT NULL,
      updated_at TEXT NOT NULL
    )
    """,
    "CREATE INDEX IF NOT EXISTS idx_products_status_id ON products(status, id DESC)",
    "CREATE INDEX IF NOT EXISTS idx_products_created_id ON products(created_at DESC, id DESC)",
    """
    CREATE TABLE IF NOT EXISTS orders (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      customer_id TEXT NOT NULL,
      status TEXT NOT NULL DEFAULT 'CREATED',
      total_cents INTEGER NOT NULL CHECK (total_cents >= 0),
      version INTEGER NOT NULL DEFAULT 1,
      created_at TEXT NOT NULL,
      updated_at TEXT NOT NULL
    )
    """,
    "CREATE INDEX IF NOT EXISTS idx_orders_status_id ON orders(status, id DESC)",
    "CREATE INDEX IF NOT EXISTS idx_orders_customer_id ON orders(customer_id, id DESC)",
    """
    CREATE TABLE IF NOT EXISTS order_lines (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      order_id INTEGER NOT NULL REFERENCES orders(id) ON DELETE CASCADE,
      product_id INTEGER NOT NULL,
      quantity INTEGER NOT NULL CHECK (quantity > 0),
      unit_price_cents INTEGER NOT NULL CHECK (unit_price_cents >= 0)
    )
    """,
    "CREATE INDEX IF NOT EXISTS idx_order_lines_order_id ON order_lines(order_id)",
    """
    CREATE TABLE IF NOT EXISTS outbox_events (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      event_id TEXT NOT NULL UNIQUE,
      aggregate_type TEXT NOT NULL,
      aggregate_id TEXT NOT NULL,
      event_type TEXT NOT NULL,
      payload TEXT NOT NULL,
      status TEXT NOT NULL DEFAULT 'PENDING',
      attempts INTEGER NOT NULL DEFAULT 0,
      created_at TEXT NOT NULL,
      published_at TEXT
    )
    """,
    "CREATE INDEX IF NOT EXISTS idx_outbox_status_id ON outbox_events(status, id)",
    """
    CREATE TABLE IF NOT EXISTS consumer_projection (
      event_id TEXT PRIMARY KEY,
      aggregate_id TEXT NOT NULL,
      event_type TEXT NOT NULL,
      processed_at TEXT NOT NULL
    )
    """,
]

HOT_QUERIES = {
    "get_product_by_id": (
        "SELECT id, sku, name, price_cents, status, version, created_at, updated_at "
        "FROM products WHERE id = ?"
    ),
    "list_products_by_status_id_keyset": (
        "SELECT id, sku, name, price_cents, status, version, created_at, updated_at "
        "FROM products WHERE status = ? AND id < ? ORDER BY id DESC LIMIT ?"
    ),
    "get_order_by_id": (
        "SELECT id, customer_id, status, total_cents, version, created_at, updated_at "
        "FROM orders WHERE id = ?"
    ),
    "list_orders_by_status_id_keyset": (
        "SELECT id, customer_id, status, total_cents, version, created_at, updated_at "
        "FROM orders WHERE status = ? AND id < ? ORDER BY id DESC LIMIT ?"
    ),
    "list_order_lines_by_order_id": (
        "SELECT id, order_id, product_id, quantity, unit_price_cents "
        "FROM order_lines WHERE order_id = ? ORDER BY id"
    ),
    "claim_pending_outbox_batch": (
        "SELECT id, event_id, aggregate_type, aggregate_id, event_type, payload, attempts, created_at "
        "FROM outbox_events WHERE status = ? ORDER BY id LIMIT ?"
    ),
    "count_outbox_by_status": (
        "SELECT COUNT(*) AS total FROM outbox_events WHERE status = ?"
    ),
}

PLAN_PARAMETERS = {
    "get_product_by_id": (1,),
    "list_products_by_status_id_keyset": ("ACTIVE", 1_000_000, 20),
    "get_order_by_id": (1,),
    "list_orders_by_status_id_keyset": ("CREATED", 1_000_000, 20),
    "list_order_lines_by_order_id": (1,),
    "claim_pending_outbox_batch": ("PENDING", 100),
    "count_outbox_by_status": ("PENDING",),
}


def configure_connection(conn: sqlite3.Connection, busy_timeout_ms: int = 10_000) -> None:
    """Apply real local durability/concurrency pragmas for the lab database."""

    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    conn.execute(f"PRAGMA busy_timeout = {int(busy_timeout_ms)}")
    conn.execute("PRAGMA journal_mode = WAL")
    conn.execute("PRAGMA synchronous = NORMAL")


def apply_schema(conn: sqlite3.Connection) -> None:
    """Create all tables/indexes idempotently and commit."""

    for statement in SCHEMA_STATEMENTS:
        conn.execute(statement)
    conn.commit()


def query_plan_report(conn: sqlite3.Connection) -> list[dict[str, object]]:
    """Run real SQLite EXPLAIN QUERY PLAN checks for every hot query."""

    report: list[dict[str, object]] = []
    for name, sql in HOT_QUERIES.items():
        rows = conn.execute(f"EXPLAIN QUERY PLAN {sql}", PLAN_PARAMETERS[name]).fetchall()
        details = [str(row[3]) for row in rows]
        joined = " | ".join(details)
        uses_index_or_primary_key = any(
            "USING INDEX" in detail or "USING INTEGER PRIMARY KEY" in detail or "USING COVERING INDEX" in detail
            for detail in details
        )
        unexpected_scan = any(
            detail.startswith("SCAN ") and "USING COVERING INDEX" not in detail
            for detail in details
        )
        report.append(
            {
                "query": name,
                "plan": details,
                "uses_index_or_primary_key": uses_index_or_primary_key,
                "unexpected_full_scan": unexpected_scan,
                "passed": uses_index_or_primary_key and not unexpected_scan,
            }
        )
    return report
