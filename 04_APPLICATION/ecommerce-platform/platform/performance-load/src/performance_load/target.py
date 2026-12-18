"""Real local loopback CRUD + transactional-outbox HTTP target.

The target binds only to 127.0.0.1, uses a real SQLite WAL database with a
bounded connection pool and persists products, orders, order lines, outbox
events and a consumer projection. It is a local timing/behavioural lab, not the
Java Spring services or a cloud deployment.
"""

from __future__ import annotations

import argparse
import json
import queue
import sqlite3
import sys
import uuid
from contextlib import contextmanager
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any, Iterator
from urllib.parse import parse_qs, urlsplit

from .schema import apply_schema, configure_connection

MAX_BODY_BYTES = 65_536
SKU_RE = None


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def _validate_sku(value: Any) -> str:
    import re

    if not isinstance(value, str) or not re.match(r"^[A-Za-z0-9._-]{3,64}$", value):
        raise ApiError(400, "Invalid SKU", "sku must match ^[A-Za-z0-9._-]{3,64}$")
    return value


def _validate_name(value: Any) -> str:
    if not isinstance(value, str) or not value.strip() or len(value) > 120:
        raise ApiError(400, "Invalid name", "name must be a non-empty string up to 120 characters")
    return value


def _validate_price(value: Any) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or value < 0 or value > 100_000_000:
        raise ApiError(400, "Invalid price_cents", "price_cents must be an integer between 0 and 100000000")
    return value


def _validate_customer(value: Any) -> str:
    if not isinstance(value, str) or not value.strip() or len(value) > 64:
        raise ApiError(400, "Invalid customer_id", "customer_id must be a non-empty string up to 64 characters")
    return value


def _positive_int(raw: Any, label: str, *, minimum: int = 1, maximum: int | None = None) -> int:
    try:
        value = int(raw)
    except (TypeError, ValueError) as error:
        raise ApiError(400, f"Invalid {label}", f"{label} must be an integer") from error
    if value < minimum or (maximum is not None and value > maximum):
        suffix = f" and <= {maximum}" if maximum is not None else ""
        raise ApiError(400, f"Invalid {label}", f"{label} must be >= {minimum}{suffix}")
    return value


class ApiError(Exception):
    def __init__(self, status: int, title: str, detail: str) -> None:
        super().__init__(detail)
        self.status = status
        self.title = title
        self.detail = detail


class ConnectionPool:
    """Bounded real SQLite connection pool used by the loopback HTTP target."""

    def __init__(self, db_path: Path, size: int) -> None:
        if size < 1 or size > 64:
            raise ValueError("pool size must be between 1 and 64")
        self.db_path = db_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._queue: queue.Queue[sqlite3.Connection] = queue.Queue(maxsize=size)
        self._connections: list[sqlite3.Connection] = []
        for _ in range(size):
            connection = sqlite3.connect(
                str(db_path),
                timeout=10.0,
                isolation_level=None,
                check_same_thread=False,
            )
            configure_connection(connection)
            apply_schema(connection)
            self._connections.append(connection)
            self._queue.put(connection)

    @contextmanager
    def acquire(self) -> Iterator[sqlite3.Connection]:
        try:
            connection = self._queue.get(timeout=10.0)
        except queue.Empty as error:
            raise ApiError(503, "Database pool exhausted", "no pooled connection available within 10 seconds") from error
        try:
            yield connection
        finally:
            self._queue.put(connection)

    def close(self) -> None:
        for _ in range(len(self._connections)):
            try:
                connection = self._queue.get_nowait()
            except queue.Empty:
                break
            connection.close()
        self._connections.clear()


def _product_from_row(row: sqlite3.Row) -> dict[str, Any]:
    return {
        "id": row["id"],
        "sku": row["sku"],
        "name": row["name"],
        "price_cents": row["price_cents"],
        "status": row["status"],
        "version": row["version"],
        "created_at": row["created_at"],
        "updated_at": row["updated_at"],
    }


def _order_from_row(row: sqlite3.Row, lines: list[sqlite3.Row]) -> dict[str, Any]:
    return {
        "id": row["id"],
        "customer_id": row["customer_id"],
        "status": row["status"],
        "total_cents": row["total_cents"],
        "version": row["version"],
        "created_at": row["created_at"],
        "updated_at": row["updated_at"],
        "lines": [
            {
                "id": line["id"],
                "product_id": line["product_id"],
                "quantity": line["quantity"],
                "unit_price_cents": line["unit_price_cents"],
            }
            for line in lines
        ],
    }


def _insert_outbox(
    connection: sqlite3.Connection,
    *,
    aggregate_type: str,
    aggregate_id: int,
    event_type: str,
    payload: dict[str, Any],
    now: str,
) -> str:
    event_id = uuid.uuid4().hex
    connection.execute(
        """
        INSERT INTO outbox_events
          (event_id, aggregate_type, aggregate_id, event_type, payload, status, attempts, created_at)
        VALUES (?, ?, ?, ?, ?, 'PENDING', 0, ?)
        """,
        (event_id, aggregate_type, str(aggregate_id), event_type, json.dumps(payload, separators=(",", ":")), now),
    )
    return event_id


class LocalLoadServer(ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = True

    def __init__(self, address: tuple[str, int], pool: ConnectionPool) -> None:
        self.pool = pool
        super().__init__(address, LocalLoadHandler)


class LocalLoadHandler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    server: LocalLoadServer

    def log_message(self, format: str, *args: Any) -> None:
        return

    def _send_json(self, status: int, payload: dict[str, Any]) -> None:
        body = json.dumps(payload, separators=(",", ":")).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _send_problem(self, status: int, title: str, detail: str) -> None:
        self._send_json(
            status,
            {
                "type": "https://example.invalid/problems/performance-load",
                "title": title,
                "status": status,
                "detail": detail,
            },
        )

    def _read_json(self) -> dict[str, Any]:
        raw_length = self.headers.get("Content-Length")
        if raw_length is None:
            raise ApiError(400, "Missing body", "Content-Length is required")
        try:
            length = int(raw_length)
        except ValueError as error:
            raise ApiError(400, "Invalid Content-Length", "Content-Length must be an integer") from error
        if length <= 0 or length > MAX_BODY_BYTES:
            raise ApiError(400, "Invalid body size", f"body must be 1-{MAX_BODY_BYTES} bytes")
        raw = self.rfile.read(length)
        try:
            payload = json.loads(raw.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as error:
            raise ApiError(400, "Invalid JSON", "request body must be valid UTF-8 JSON") from error
        if not isinstance(payload, dict):
            raise ApiError(400, "Invalid JSON", "request body must be a JSON object")
        return payload

    def _discard_optional_body(self) -> None:
        raw_length = self.headers.get("Content-Length")
        if raw_length is None:
            return
        try:
            length = int(raw_length)
        except ValueError as error:
            raise ApiError(400, "Invalid Content-Length", "Content-Length must be an integer") from error
        if length < 0 or length > MAX_BODY_BYTES:
            raise ApiError(400, "Invalid body size", f"body must be <= {MAX_BODY_BYTES} bytes")
        if length > 0:
            self.rfile.read(length)

    def _dispatch(self, method: str) -> None:
        try:
            self._handle(method)
        except ApiError as error:
            self._send_problem(error.status, error.title, error.detail)
        except sqlite3.Error as error:
            self._send_problem(503, "Database unavailable", f"local SQLite operation failed: {type(error).__name__}")
        except Exception:
            self._send_problem(500, "Internal local target error", "unexpected error in local performance target")

    def do_GET(self) -> None:
        self._dispatch("GET")

    def do_POST(self) -> None:
        self._dispatch("POST")

    def do_PATCH(self) -> None:
        self._dispatch("PATCH")

    def do_DELETE(self) -> None:
        self._dispatch("DELETE")

    def _handle(self, method: str) -> None:
        parsed = urlsplit(self.path)
        path = parsed.path
        query = parse_qs(parsed.query)
        segments = [segment for segment in path.split("/") if segment]

        if method == "GET" and path == "/health/live":
            self._send_json(200, {"status": "UP"})
            return
        if method == "GET" and path == "/health/ready":
            with self.server.pool.acquire() as connection:
                connection.execute("SELECT 1").fetchone()
            self._send_json(200, {"status": "UP", "database": "sqlite-wal"})
            return
        if method == "POST" and path == "/v1/products":
            self._create_product()
            return
        if method == "GET" and path == "/v1/products":
            self._list_products(query)
            return
        if segments[:2] == ["v1", "products"] and len(segments) == 3:
            product_id = _positive_int(segments[2], "product id")
            if method == "GET":
                self._get_product(product_id)
                return
            if method == "PATCH":
                self._update_product(product_id)
                return
            if method == "DELETE":
                self._delete_product(product_id)
                return
        if method == "POST" and path == "/v1/orders":
            self._create_order()
            return
        if method == "GET" and path == "/v1/orders":
            self._list_orders(query)
            return
        if segments[:2] == ["v1", "orders"] and len(segments) == 3 and method == "GET":
            self._get_order(_positive_int(segments[2], "order id"))
            return
        if method == "POST" and path == "/v1/outbox/drain":
            self._drain_outbox(query)
            return
        if method == "GET" and path == "/v1/outbox/stats":
            self._outbox_stats()
            return
        self._send_problem(404, "Not found", "no local load endpoint matches this path and method")

    def _create_product(self) -> None:
        payload = self._read_json()
        sku = _validate_sku(payload.get("sku"))
        name = _validate_name(payload.get("name"))
        price = _validate_price(payload.get("price_cents"))
        now = utc_now()
        with self.server.pool.acquire() as connection:
            connection.execute("BEGIN IMMEDIATE")
            try:
                cursor = connection.execute(
                    """
                    INSERT INTO products (sku, name, price_cents, status, version, created_at, updated_at)
                    VALUES (?, ?, ?, 'ACTIVE', 1, ?, ?)
                    """,
                    (sku, name, price, now, now),
                )
                product_id = int(cursor.lastrowid)
                event_id = _insert_outbox(
                    connection,
                    aggregate_type="Product",
                    aggregate_id=product_id,
                    event_type="ProductCreated",
                    payload={"productId": product_id, "sku": sku, "priceCents": price},
                    now=now,
                )
                connection.execute("COMMIT")
            except sqlite3.IntegrityError as error:
                connection.execute("ROLLBACK")
                raise ApiError(409, "Product conflict", "sku must be unique") from error
            except Exception:
                connection.execute("ROLLBACK")
                raise
            row = connection.execute("SELECT * FROM products WHERE id = ?", (product_id,)).fetchone()
            self._send_json(201, {"product": _product_from_row(row), "event_id": event_id})

    def _get_product(self, product_id: int) -> None:
        with self.server.pool.acquire() as connection:
            row = connection.execute("SELECT * FROM products WHERE id = ?", (product_id,)).fetchone()
        if row is None:
            raise ApiError(404, "Product not found", "product does not exist")
        self._send_json(200, {"product": _product_from_row(row)})

    def _update_product(self, product_id: int) -> None:
        payload = self._read_json()
        expected_version = payload.get("expected_version")
        if expected_version is not None:
            expected_version = _positive_int(expected_version, "expected_version")
        updates: dict[str, Any] = {}
        if "name" in payload:
            updates["name"] = _validate_name(payload["name"])
        if "price_cents" in payload:
            updates["price_cents"] = _validate_price(payload["price_cents"])
        if not updates:
            raise ApiError(400, "No updates", "provide at least name or price_cents")
        now = utc_now()
        with self.server.pool.acquire() as connection:
            connection.execute("BEGIN IMMEDIATE")
            try:
                row = connection.execute("SELECT * FROM products WHERE id = ?", (product_id,)).fetchone()
                if row is None:
                    raise ApiError(404, "Product not found", "product does not exist")
                if row["status"] == "DELETED":
                    raise ApiError(409, "Product deleted", "deleted products cannot be updated")
                if expected_version is not None and row["version"] != expected_version:
                    raise ApiError(409, "Version conflict", "expected_version does not match current product version")
                name = updates.get("name", row["name"])
                price = updates.get("price_cents", row["price_cents"])
                connection.execute(
                    "UPDATE products SET name = ?, price_cents = ?, version = version + 1, updated_at = ? WHERE id = ?",
                    (name, price, now, product_id),
                )
                event_id = _insert_outbox(
                    connection,
                    aggregate_type="Product",
                    aggregate_id=product_id,
                    event_type="ProductUpdated",
                    payload={"productId": product_id, "version": row["version"] + 1, "priceCents": price},
                    now=now,
                )
                connection.execute("COMMIT")
            except ApiError:
                connection.execute("ROLLBACK")
                raise
            except Exception:
                connection.execute("ROLLBACK")
                raise
            updated = connection.execute("SELECT * FROM products WHERE id = ?", (product_id,)).fetchone()
            self._send_json(200, {"product": _product_from_row(updated), "event_id": event_id})

    def _delete_product(self, product_id: int) -> None:
        now = utc_now()
        with self.server.pool.acquire() as connection:
            connection.execute("BEGIN IMMEDIATE")
            try:
                row = connection.execute("SELECT * FROM products WHERE id = ?", (product_id,)).fetchone()
                if row is None:
                    raise ApiError(404, "Product not found", "product does not exist")
                if row["status"] != "DELETED":
                    connection.execute(
                        "UPDATE products SET status = 'DELETED', version = version + 1, updated_at = ? WHERE id = ?",
                        (now, product_id),
                    )
                    event_id = _insert_outbox(
                        connection,
                        aggregate_type="Product",
                        aggregate_id=product_id,
                        event_type="ProductDeleted",
                        payload={"productId": product_id, "version": row["version"] + 1},
                        now=now,
                    )
                else:
                    event_id = None
                connection.execute("COMMIT")
            except ApiError:
                connection.execute("ROLLBACK")
                raise
            except Exception:
                connection.execute("ROLLBACK")
                raise
            updated = connection.execute("SELECT * FROM products WHERE id = ?", (product_id,)).fetchone()
            self._send_json(200, {"product": _product_from_row(updated), "event_id": event_id})

    def _list_products(self, query: dict[str, list[str]]) -> None:
        limit = _positive_int(query.get("limit", ["20"])[0], "limit", minimum=1, maximum=100)
        cursor_raw = query.get("cursor", [None])[0]
        cursor = None if cursor_raw in (None, "") else _positive_int(cursor_raw, "cursor")
        with self.server.pool.acquire() as connection:
            if cursor is None:
                rows = connection.execute(
                    """
                    SELECT * FROM products WHERE status = 'ACTIVE'
                    ORDER BY id DESC LIMIT ?
                    """,
                    (limit + 1,),
                ).fetchall()
            else:
                rows = connection.execute(
                    """
                    SELECT * FROM products WHERE status = 'ACTIVE' AND id < ?
                    ORDER BY id DESC LIMIT ?
                    """,
                    (cursor, limit + 1),
                ).fetchall()
        has_more = len(rows) > limit
        page = rows[:limit]
        next_cursor = page[-1]["id"] if has_more and page else None
        self._send_json(
            200,
            {
                "items": [_product_from_row(row) for row in page],
                "next_cursor": next_cursor,
                "has_more": has_more,
            },
        )

    def _create_order(self) -> None:
        payload = self._read_json()
        customer_id = _validate_customer(payload.get("customer_id"))
        raw_items = payload.get("items")
        if not isinstance(raw_items, list) or not 1 <= len(raw_items) <= 20:
            raise ApiError(400, "Invalid items", "items must contain 1-20 entries")
        items: list[tuple[int, int]] = []
        for raw in raw_items:
            if not isinstance(raw, dict):
                raise ApiError(400, "Invalid items", "each item must be an object")
            product_id = _positive_int(raw.get("product_id"), "product_id")
            quantity = _positive_int(raw.get("quantity"), "quantity", minimum=1, maximum=100)
            items.append((product_id, quantity))
        now = utc_now()
        with self.server.pool.acquire() as connection:
            connection.execute("BEGIN IMMEDIATE")
            try:
                lines_to_insert: list[tuple[int, int, int]] = []
                total_cents = 0
                for product_id, quantity in items:
                    product = connection.execute(
                        "SELECT * FROM products WHERE id = ? AND status = 'ACTIVE'", (product_id,)
                    ).fetchone()
                    if product is None:
                        raise ApiError(409, "Product unavailable", f"product {product_id} is not active")
                    unit_price = int(product["price_cents"])
                    total_cents += unit_price * quantity
                    lines_to_insert.append((product_id, quantity, unit_price))
                order_cursor = connection.execute(
                    """
                    INSERT INTO orders (customer_id, status, total_cents, version, created_at, updated_at)
                    VALUES (?, 'CREATED', ?, 1, ?, ?)
                    """,
                    (customer_id, total_cents, now, now),
                )
                order_id = int(order_cursor.lastrowid)
                for product_id, quantity, unit_price in lines_to_insert:
                    connection.execute(
                        """
                        INSERT INTO order_lines (order_id, product_id, quantity, unit_price_cents)
                        VALUES (?, ?, ?, ?)
                        """,
                        (order_id, product_id, quantity, unit_price),
                    )
                event_id = _insert_outbox(
                    connection,
                    aggregate_type="Order",
                    aggregate_id=order_id,
                    event_type="OrderCreated",
                    payload={
                        "orderId": order_id,
                        "customerId": customer_id,
                        "totalCents": total_cents,
                        "items": [
                            {"productId": product_id, "quantity": quantity, "unitPriceCents": unit_price}
                            for product_id, quantity, unit_price in lines_to_insert
                        ],
                    },
                    now=now,
                )
                connection.execute("COMMIT")
            except ApiError:
                connection.execute("ROLLBACK")
                raise
            except Exception:
                connection.execute("ROLLBACK")
                raise
            order_row = connection.execute("SELECT * FROM orders WHERE id = ?", (order_id,)).fetchone()
            line_rows = connection.execute(
                "SELECT * FROM order_lines WHERE order_id = ? ORDER BY id", (order_id,)
            ).fetchall()
            self._send_json(201, {"order": _order_from_row(order_row, line_rows), "event_id": event_id})

    def _get_order(self, order_id: int) -> None:
        with self.server.pool.acquire() as connection:
            row = connection.execute("SELECT * FROM orders WHERE id = ?", (order_id,)).fetchone()
            if row is None:
                raise ApiError(404, "Order not found", "order does not exist")
            lines = connection.execute(
                "SELECT * FROM order_lines WHERE order_id = ? ORDER BY id", (order_id,)
            ).fetchall()
        self._send_json(200, {"order": _order_from_row(row, lines)})

    def _list_orders(self, query: dict[str, list[str]]) -> None:
        limit = _positive_int(query.get("limit", ["20"])[0], "limit", minimum=1, maximum=100)
        status = query.get("status", [None])[0]
        if status is not None and (not status or len(status) > 32):
            raise ApiError(400, "Invalid status", "status must be a bounded non-empty string")
        cursor_raw = query.get("cursor", [None])[0]
        cursor = None if cursor_raw in (None, "") else _positive_int(cursor_raw, "cursor")
        with self.server.pool.acquire() as connection:
            if status is not None and cursor is not None:
                rows = connection.execute(
                    "SELECT * FROM orders WHERE status = ? AND id < ? ORDER BY id DESC LIMIT ?",
                    (status, cursor, limit + 1),
                ).fetchall()
            elif status is not None:
                rows = connection.execute(
                    "SELECT * FROM orders WHERE status = ? ORDER BY id DESC LIMIT ?",
                    (status, limit + 1),
                ).fetchall()
            elif cursor is not None:
                rows = connection.execute(
                    "SELECT * FROM orders WHERE id < ? ORDER BY id DESC LIMIT ?",
                    (cursor, limit + 1),
                ).fetchall()
            else:
                rows = connection.execute(
                    "SELECT * FROM orders ORDER BY id DESC LIMIT ?", (limit + 1,)
                ).fetchall()
        has_more = len(rows) > limit
        page = rows[:limit]
        next_cursor = page[-1]["id"] if has_more and page else None
        self._send_json(
            200,
            {
                "items": [
                    {
                        "id": row["id"],
                        "customer_id": row["customer_id"],
                        "status": row["status"],
                        "total_cents": row["total_cents"],
                        "version": row["version"],
                        "created_at": row["created_at"],
                        "updated_at": row["updated_at"],
                    }
                    for row in page
                ],
                "next_cursor": next_cursor,
                "has_more": has_more,
            },
        )

    def _drain_outbox(self, query: dict[str, list[str]]) -> None:
        self._discard_optional_body()
        limit = _positive_int(query.get("limit", ["100"])[0], "limit", minimum=1, maximum=500)
        now = utc_now()
        with self.server.pool.acquire() as connection:
            connection.execute("BEGIN IMMEDIATE")
            try:
                rows = connection.execute(
                    """
                    SELECT * FROM outbox_events WHERE status = 'PENDING' ORDER BY id LIMIT ?
                    """,
                    (limit,),
                ).fetchall()
                for row in rows:
                    connection.execute(
                        """
                        UPDATE outbox_events
                        SET status = 'PUBLISHED', attempts = attempts + 1, published_at = ?
                        WHERE id = ? AND status = 'PENDING'
                        """,
                        (now, row["id"]),
                    )
                    connection.execute(
                        """
                        INSERT OR IGNORE INTO consumer_projection (event_id, aggregate_id, event_type, processed_at)
                        VALUES (?, ?, ?, ?)
                        """,
                        (row["event_id"], row["aggregate_id"], row["event_type"], now),
                    )
                remaining = connection.execute(
                    "SELECT COUNT(*) AS total FROM outbox_events WHERE status = 'PENDING'"
                ).fetchone()["total"]
                connection.execute("COMMIT")
            except Exception:
                connection.execute("ROLLBACK")
                raise
        self._send_json(200, {"drained": len(rows), "remaining": int(remaining)})

    def _outbox_stats(self) -> None:
        with self.server.pool.acquire() as connection:
            rows = connection.execute(
                "SELECT status, COUNT(*) AS total FROM outbox_events GROUP BY status ORDER BY status"
            ).fetchall()
            projected = connection.execute("SELECT COUNT(*) AS total FROM consumer_projection").fetchone()["total"]
            products = connection.execute("SELECT COUNT(*) AS total FROM products").fetchone()["total"]
            orders = connection.execute("SELECT COUNT(*) AS total FROM orders").fetchone()["total"]
        by_status = {row["status"]: int(row["total"]) for row in rows}
        self._send_json(
            200,
            {
                "outbox_by_status": by_status,
                "outbox_pending": by_status.get("PENDING", 0),
                "outbox_published": by_status.get("PUBLISHED", 0),
                "consumer_projected": int(projected),
                "products_total": int(products),
                "orders_total": int(orders),
            },
        )


def create_server(db_path: Path, *, port: int = 0, pool_size: int = 8) -> LocalLoadServer:
    pool = ConnectionPool(db_path, pool_size)
    try:
        return LocalLoadServer(("127.0.0.1", port), pool)
    except Exception:
        pool.close()
        raise


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Local loopback CRUD/outbox load target")
    parser.add_argument("--db", required=True, help="SQLite database path (temporary disposable file preferred)")
    parser.add_argument("--port", type=int, default=0, help="Loopback port; 0 selects an ephemeral port")
    parser.add_argument("--pool-size", type=int, default=8, help="Bounded SQLite connection pool size")
    args = parser.parse_args(argv)
    if args.port < 0 or args.port > 65_535:
        print("invalid port", file=sys.stderr)
        return 2
    server = create_server(Path(args.db), port=args.port, pool_size=args.pool_size)
    try:
        print(
            json.dumps({"status": "READY", "host": "127.0.0.1", "port": server.server_address[1], "pool_size": args.pool_size}),
            flush=True,
        )
        server.serve_forever(poll_interval=0.05)
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
        server.pool.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
