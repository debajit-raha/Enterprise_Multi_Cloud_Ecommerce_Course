#!/usr/bin/env python3
"""Register every event schema in a real Schema Registry and prove BACKWARD_TRANSITIVE enforcement."""
from pathlib import Path
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
BASE = os.environ.get("SCHEMA_REGISTRY_URL", "http://127.0.0.1:18085").rstrip("/")


def call(method, path, body=None, expected=(200, 201)):
    data = None if body is None else json.dumps(body).encode()
    req = urllib.request.Request(BASE + path, data=data, method=method,
                                 headers={"Content-Type": "application/vnd.schemaregistry.v1+json"})
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            status = resp.status
            text = resp.read().decode()
    except urllib.error.HTTPError as exc:
        status = exc.code
        text = exc.read().decode()
    if status not in expected:
        raise RuntimeError(f"{method} {path} -> {status}: {text}")
    return status, (json.loads(text) if text else None)


def wait_ready():
    last = None
    for _ in range(60):
        try:
            call("GET", "/subjects", expected=(200,))
            return
        except Exception as exc:  # retry startup only
            last = exc
            time.sleep(2)
    raise RuntimeError(f"Schema Registry not ready: {last}")


wait_ready()
call("PUT", "/config", {"compatibility": "BACKWARD_TRANSITIVE"})
catalogue = json.loads((ROOT / "subjects.json").read_text())
registered = []
for entry in catalogue["subjects"]:
    subject = entry["subject"]
    schema_path = ROOT / entry["schemaFile"]
    schema_text = schema_path.read_text()
    call("PUT", "/config/" + urllib.parse.quote(subject, safe=""), {"compatibility": "BACKWARD_TRANSITIVE"})
    _, result = call("POST", "/subjects/" + urllib.parse.quote(subject, safe="") + "/versions",
                     {"schemaType": "JSON", "schema": schema_text})
    _, latest = call("GET", "/subjects/" + urllib.parse.quote(subject, safe="") + "/versions/latest")
    if latest.get("subject") != subject or latest.get("schemaType") != "JSON":
        raise RuntimeError(f"Unexpected latest schema for {subject}: {latest}")
    registered.append((subject, result.get("id") if isinstance(result, dict) else result))

probe_subject = "contracts.compatibility.probe-value"
probe_url = "/subjects/" + urllib.parse.quote(probe_subject, safe="")
try:
    call("DELETE", probe_url, expected=(200, 404))
except Exception:
    pass
call("PUT", "/config" + "/" + urllib.parse.quote(probe_subject, safe=""), {"compatibility": "BACKWARD_TRANSITIVE"})
baseline = {
    "$schema": "https://json-schema.org/draft/2020-12/schema",
    "type": "object",
    "additionalProperties": False,
    "required": ["eventId"],
    "properties": {"eventId": {"type": "string"}}
}
call("POST", probe_url + "/versions", {"schemaType": "JSON", "schema": json.dumps(baseline)})
additive = {
    "$schema": "https://json-schema.org/draft/2020-12/schema",
    "type": "object",
    "additionalProperties": False,
    "required": ["eventId"],
    "properties": {"eventId": {"type": "string"}, "optionalNote": {"type": "string"}}
}
call("POST", probe_url + "/versions", {"schemaType": "JSON", "schema": json.dumps(additive)})
breaking = {
    "$schema": "https://json-schema.org/draft/2020-12/schema",
    "type": "object",
    "additionalProperties": False,
    "required": ["eventId", "newRequiredField"],
    "properties": {"eventId": {"type": "string"}, "newRequiredField": {"type": "string"}}
}
status, _ = call("POST", probe_url + "/versions",
                 {"schemaType": "JSON", "schema": json.dumps(breaking)}, expected=(409, 422))
call("DELETE", probe_url, expected=(200, 404))

_, subjects = call("GET", "/subjects")
subject_set = set(subjects)
missing = [s for s, _ in registered if s not in subject_set]
if missing:
    raise RuntimeError(f"Registered subjects missing: {missing}")
print(f"OK: registered {len(registered)} JSON Schemas; compatible additive change accepted; breaking change rejected HTTP {status}; cleanup complete")
