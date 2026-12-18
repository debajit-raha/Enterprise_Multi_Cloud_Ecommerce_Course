#!/usr/bin/env python3
"""Synthetic probe server for the isolated OpenShift comparison lab.

No cloud SDK, credential or external dependency. It serves only local lab
health/info endpoints and is mounted from a ConfigMap into the lab container.
"""

from __future__ import annotations

import json
import os
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit


class ProbeHandler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    server_version = "EcomOpenShiftLabProbe/1.0"

    def log_message(self, format: str, *args: object) -> None:
        message = format % args if args else format
        print(
            json.dumps(
                {
                    "event": "http_request",
                    "message": message,
                    "timestamp": datetime.now(timezone.utc)
                    .isoformat(timespec="seconds")
                    .replace("+00:00", "Z"),
                },
                separators=(",", ":"),
            ),
            flush=True,
        )

    def _send_json(self, status: int, payload: dict[str, object], extra_headers: dict[str, str] | None = None) -> None:
        body = json.dumps(payload, separators=(",", ":")).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        if extra_headers:
            for key, value in extra_headers.items():
                self.send_header(key, value)
        self.end_headers()
        self.wfile.write(body)

    def _handle(self, method: str) -> None:
        path = urlsplit(self.path).path
        if method not in {"GET", "HEAD"}:
            self._send_json(
                405,
                {"error": "method_not_allowed", "allowed": "GET, HEAD"},
                {"Allow": "GET, HEAD"},
            )
            return
        if path in {"/health/live", "/health/ready"}:
            self._send_json(
                200,
                {
                    "status": "UP",
                    "service": "catalog-lab",
                    "environment": os.environ.get("APP_ENV", "openshift-lab"),
                    "data_class": os.environ.get("DATA_CLASS", "synthetic"),
                },
            )
            return
        if path == "/api/info":
            self._send_json(
                200,
                {
                    "service": "catalog-lab",
                    "description": "Synthetic probe for isolated OpenShift comparison lab; not the Java catalog service.",
                    "environment": os.environ.get("APP_ENV", "openshift-lab"),
                    "data_class": os.environ.get("DATA_CLASS", "synthetic"),
                    "lab_track": "openshift-isolated-lab",
                    "boundary": os.environ.get("LAB_BOUNDARY", "isolated-openshift-namespace"),
                },
            )
            return
        self._send_json(
            404,
            {
                "type": "urn:ecom:openshift-lab:not-found",
                "title": "Not found",
                "status": 404,
                "detail": "No synthetic OpenShift lab probe endpoint matches this path.",
            },
        )

    def do_GET(self) -> None:
        self._handle("GET")

    def do_HEAD(self) -> None:
        self._handle("HEAD")

    def do_POST(self) -> None:
        self._handle("POST")

    def do_PUT(self) -> None:
        self._handle("PUT")

    def do_PATCH(self) -> None:
        self._handle("PATCH")

    def do_DELETE(self) -> None:
        self._handle("DELETE")


class ProbeServer(ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = True


def main() -> int:
    host = os.environ.get("LAB_BIND_HOST", "0.0.0.0")
    port = int(os.environ.get("HTTP_PORT", "8080"))
    server = ProbeServer((host, port), ProbeHandler)
    actual_port = int(server.server_address[1])
    print(json.dumps({"event": "ready", "host": host, "port": actual_port}), flush=True)
    try:
        server.serve_forever(poll_interval=0.05)
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
