#!/usr/bin/env python3
"""Local-only synthetic HTTP probe used by the environment lifecycle CLI.

The probe binds to loopback only and never calls a cloud API. It exists so the
local-demo environment can exercise real process start/stop, health checks,
logs, evidence capture and residual checks without needing Docker or AWS.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import signal
import sys
import threading
import time
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

VERSION = "1.0.0"
ALLOWED_HOSTS = {"127.0.0.1", "localhost", "::1"}


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def write_json_atomic(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_name(f".{path.name}.{os.getpid()}.tmp")
    with temp.open("w", encoding="utf-8") as handle:
        json.dump(payload, handle, indent=2, sort_keys=True)
        handle.write("\n")
    os.chmod(temp, 0o600)
    os.replace(temp, path)


class ProbeState:
    def __init__(self, environment: str, profile: str, data_dir: Path, instance_token: str) -> None:
        self.environment = environment
        self.profile = profile
        self.data_dir = data_dir
        self.instance_token = instance_token
        self.started_at = utc_now()
        self.pid = os.getpid()
        self.instance_id = hashlib.sha256(instance_token.encode("utf-8")).hexdigest()[:12]
        self.marker_path = data_dir / "probe-state.json"


class ProbeHandler(BaseHTTPRequestHandler):
    server_version = f"EnvironmentLifecycleProbe/{VERSION}"
    protocol_version = "HTTP/1.1"

    @property
    def probe(self) -> ProbeState:
        return self.server.probe

    def log_message(self, fmt: str, *args: object) -> None:
        self._emit("INFO", fmt % args)

    def _emit(self, level: str, message: str) -> None:
        line = json.dumps(
            {
                "timestamp": utc_now(),
                "level": level,
                "component": "environment-lifecycle-probe",
                "environment": self.probe.environment,
                "profile": self.probe.profile,
                "pid": self.probe.pid,
                "message": message,
            },
            sort_keys=True,
        )
        print(line, flush=True)

    def _send(self, status: int, payload: dict) -> None:
        body = (json.dumps(payload, sort_keys=True) + "\n").encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _not_found(self) -> None:
        self._send(
            404,
            {
                "status": "NOT_FOUND",
                "path": self.path,
                "detail": "Local synthetic probe only exposes health and /api/info,/api/synthetic.",
            },
        )

    def do_GET(self) -> None:
        path = self.path.split("?", 1)[0]
        if path == "/health/live":
            self._send(
                200,
                {
                    "status": "UP",
                    "service": "environment-lifecycle-probe",
                    "environment": self.probe.environment,
                    "profile": self.probe.profile,
                    "pid": self.probe.pid,
                    "version": VERSION,
                },
            )
        elif path == "/health/ready":
            ready = self.probe.marker_path.is_file() and os.access(self.probe.data_dir, os.W_OK)
            self._send(
                200 if ready else 503,
                {
                    "status": "READY" if ready else "NOT_READY",
                    "environment": self.probe.environment,
                    "profile": self.probe.profile,
                    "data_dir": str(self.probe.data_dir),
                    "marker_present": self.probe.marker_path.is_file(),
                },
            )
        elif path == "/api/info":
            self._send(
                200,
                {
                    "status": "OK",
                    "service": "environment-lifecycle-probe",
                    "environment": self.probe.environment,
                    "profile": self.probe.profile,
                    "instance_id": self.probe.instance_id,
                    "pid": self.probe.pid,
                    "started_at": self.probe.started_at,
                    "billing": "none (localhost only; no cloud resource)",
                    "synthetic_only": True,
                    "version": VERSION,
                },
            )
        elif path == "/api/synthetic":
            try:
                marker = json.loads(self.probe.marker_path.read_text(encoding="utf-8"))
                self._send(200, {"status": "OK", "data": marker})
            except (OSError, json.JSONDecodeError) as error:
                self._send(503, {"status": "NOT_READY", "detail": f"synthetic marker unavailable: {error}"})
        else:
            self._not_found()

    def do_POST(self) -> None:
        self._send(
            405,
            {
                "status": "METHOD_NOT_ALLOWED",
                "detail": "The local lifecycle probe is read-only; no state is mutated over HTTP.",
            },
        )

    def do_PUT(self) -> None:
        self.do_POST()

    def do_DELETE(self) -> None:
        self.do_POST()


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Loopback-only synthetic lifecycle probe.")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, required=True)
    parser.add_argument("--environment", required=True)
    parser.add_argument("--profile", required=True)
    parser.add_argument("--instance-token", required=True)
    parser.add_argument("--data-dir", required=True)
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv if argv is not None else sys.argv[1:])
    if args.host not in ALLOWED_HOSTS:
        print(f"refusing non-loopback host for local probe: {args.host}", file=sys.stderr)
        return 2
    if not (1 <= args.port <= 65535):
        print(f"invalid port: {args.port}", file=sys.stderr)
        return 2

    data_dir = Path(args.data_dir).resolve()
    data_dir.mkdir(parents=True, exist_ok=True)
    state = ProbeState(args.environment, args.profile, data_dir, args.instance_token)
    write_json_atomic(
        state.marker_path,
        {
            "synthetic": True,
            "environment": state.environment,
            "profile": state.profile,
            "instance_id": state.instance_id,
            "pid": state.pid,
            "started_at": state.started_at,
            "billing": "none (localhost only)",
            "note": "Synthetic marker for lifecycle persistence and residual teaching only.",
        },
    )

    server = ThreadingHTTPServer((args.host, args.port), ProbeHandler)
    server.daemon_threads = True
    server.probe = state

    def request_shutdown(signum: int, _frame: object) -> None:
        state_emit = json.dumps(
            {
                "timestamp": utc_now(),
                "level": "INFO",
                "component": "environment-lifecycle-probe",
                "environment": state.environment,
                "pid": state.pid,
                "message": f"received signal {signum}; shutting down",
            },
            sort_keys=True,
        )
        print(state_emit, flush=True)
        threading.Thread(target=server.shutdown, daemon=True).start()

    signal.signal(signal.SIGTERM, request_shutdown)
    signal.signal(signal.SIGINT, request_shutdown)

    startup = json.dumps(
        {
            "timestamp": utc_now(),
            "level": "INFO",
            "component": "environment-lifecycle-probe",
            "environment": state.environment,
            "profile": state.profile,
            "pid": state.pid,
            "message": f"listening on http://{args.host}:{args.port} (loopback only, no cloud)",
        },
        sort_keys=True,
    )
    print(startup, flush=True)
    try:
        server.serve_forever(poll_interval=0.2)
    finally:
        server.server_close()
        print(
            json.dumps(
                {
                    "timestamp": utc_now(),
                    "level": "INFO",
                    "component": "environment-lifecycle-probe",
                    "environment": state.environment,
                    "pid": state.pid,
                    "message": "stopped cleanly",
                },
                sort_keys=True,
            ),
            flush=True,
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
