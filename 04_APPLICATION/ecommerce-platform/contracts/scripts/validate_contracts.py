#!/usr/bin/env python3
"""Offline structural validation of OpenAPI, AsyncAPI and JSON Schema contracts."""
from pathlib import Path
import json
import re
import sys
import yaml

ROOT = Path(__file__).resolve().parents[1]
SERVICES = {
    "catalog-service": {"catalog.read", "catalog.write"},
    "order-service": {"orders.write", "orders.read.own", "orders.read.all",
                      "orders.internal.reference", "orders.internal.compensate"},
    "inventory-service": {"inventory.read", "inventory.write"},
    "payment-service": {"payments.write", "payments.read"},
    "invoice-service": {"invoices.write", "invoices.read.own", "invoices.read.all"},
    "audit-service": {"audit.read"},
    "notification-service": {"notifications.read"},
    "analytics-service": {"analytics.read"},
}
TOPICS = {
    "ecom.catalog.v1", "ecom.inventory.v1", "ecom.orders.v1", "ecom.payments.v1",
    "ecom.invoices.v1", "ecom.invoices.storage.v1", "ecom.notifications.v1", "ecom.analytics.v1",
}
PROBLEM_FIELDS = {"type", "title", "status", "detail", "instance", "code", "correlationId"}
FORBIDDEN_REQUIRED_PAYLOAD = {"email", "phone", "cardNumber", "pan", "cvv", "trackData"}

errors = []


def fail(msg):
    errors.append(msg)


def resolve_local_ref(doc, ref, source):
    if not ref.startswith("#/"):
        fail(f"{source}: non-local ref not expected here: {ref}")
        return False
    node = doc
    for part in ref[2:].split("/"):
        part = part.replace("~1", "/").replace("~0", "~")
        if not isinstance(node, dict) or part not in node:
            fail(f"{source}: unresolved ref {ref}")
            return False
        node = node[part]
    return True


def validate_openapi(path, expected_scopes):
    doc = yaml.safe_load(path.read_text())
    if not isinstance(doc, dict) or not str(doc.get("openapi", "")).startswith("3.1"):
        fail(f"{path.name}: openapi must be 3.1.x")
        return
    if not doc.get("info", {}).get("title") or not doc.get("info", {}).get("version"):
        fail(f"{path.name}: info.title/version required")
    scheme = doc.get("components", {}).get("securitySchemes", {}).get("oauth2", {})
    if scheme.get("type") != "oauth2":
        fail(f"{path.name}: oauth2 security scheme required")
    scheme_scopes = set()
    for flow in scheme.get("flows", {}).values():
        if not flow.get("tokenUrl"):
            fail(f"{path.name}: oauth2 flow missing tokenUrl")
        scheme_scopes.update(flow.get("scopes", {}).keys())
    if not expected_scopes.issubset(scheme_scopes):
        fail(f"{path.name}: missing oauth2 scopes {expected_scopes - scheme_scopes}")
    schemas = doc.get("components", {}).get("schemas", {})
    pd = schemas.get("ProblemDetail", {})
    if not PROBLEM_FIELDS.issubset(set(pd.get("properties", {}).keys())):
        fail(f"{path.name}: ProblemDetail missing required RFC9457 fields")
    paths = doc.get("paths", {})
    if not paths:
        fail(f"{path.name}: no paths")
    for p, methods in paths.items():
        for method, operation in methods.items():
            if method not in {"get", "post", "put", "patch", "delete"}:
                fail(f"{path.name}: invalid method {method} on {p}")
                continue
            if not operation.get("operationId"):
                fail(f"{path.name}: missing operationId {method} {p}")
            if not operation.get("responses"):
                fail(f"{path.name}: missing responses {method} {p}")
            sec = operation.get("security")
            if sec is None:
                sec = doc.get("security", [])
            scopes_used = set()
            for req in sec:
                for _, scopes in req.items():
                    scopes_used.update(scopes)
            if p.startswith("/health") or p == "/actuator/info" or "/webhooks/" in p or "/receipts/" in p:
                if sec != []:
                    fail(f"{path.name}: public route must set security: [] for {method} {p}")
            else:
                if not scopes_used or not scopes_used.issubset(expected_scopes):
                    fail(f"{path.name}: invalid/empty scopes {scopes_used} for {method} {p}")
            for code, response in operation.get("responses", {}).items():
                if not str(code).isdigit() and not re.match(r"^[1-5]XX$", str(code)):
                    fail(f"{path.name}: invalid response code {code} {method} {p}")
                if "content" in response:
                    content = response["content"]
                    for media in content.values():
                        sch = media.get("schema", {})
                        if "$ref" in sch:
                            resolve_local_ref(doc, sch["$ref"], path.name)
            rb = operation.get("requestBody", {})
            for media in rb.get("content", {}).values():
                sch = media.get("schema", {})
                if "$ref" in sch:
                    resolve_local_ref(doc, sch["$ref"], path.name)
    # resolve all schema refs recursively
    for name, schema in schemas.items():
        def walk(node):
            if isinstance(node, dict):
                if "$ref" in node:
                    resolve_local_ref(doc, node["$ref"], f"{path.name}#{name}")
                for v in node.values():
                    walk(v)
            elif isinstance(node, list):
                for v in node:
                    walk(v)
        walk(schema)


subjects = json.loads((ROOT / "subjects.json").read_text())
entries = subjects.get("subjects", [])
if subjects.get("compatibility") != "BACKWARD_TRANSITIVE":
    fail("subjects.json compatibility must be BACKWARD_TRANSITIVE")
if not entries:
    fail("subjects.json has no subjects")
subjects_by_event = {}
topics_seen = set()
for entry in entries:
    et = entry["eventType"]
    topic = entry["topic"]
    subject = entry["subject"]
    sf = ROOT / entry["schemaFile"]
    if subject != f"{topic}-{et}-value":
        fail(f"subject naming mismatch {subject} for {et}")
    if not sf.is_file():
        fail(f"missing schema file {entry['schemaFile']}")
        continue
    try:
        schema = json.loads(sf.read_text())
    except Exception as exc:
        fail(f"invalid JSON {sf.name}: {exc}")
        continue
    if schema.get("type") != "object":
        fail(f"{sf.name}: root type must be object")
    required = set(schema.get("required", []))
    want_req = {"eventId", "eventType", "eventVersion", "occurredAt", "producer",
                "aggregateType", "aggregateId", "correlationId", "schemaSubject", "payload"}
    if not want_req.issubset(required):
        fail(f"{sf.name}: envelope required fields missing {want_req - required}")
    props = schema.get("properties", {})
    if props.get("eventType", {}).get("const") != et:
        fail(f"{sf.name}: eventType const mismatch")
    if props.get("schemaSubject", {}).get("const") != subject:
        fail(f"{sf.name}: schemaSubject const mismatch")
    payload = props.get("payload", {})
    payload_props = set(payload.get("properties", {}).keys())
    payload_req = set(payload.get("required", []))
    if not payload_req.issubset(payload_props):
        fail(f"{sf.name}: payload required field not declared")
    if payload_req & FORBIDDEN_REQUIRED_PAYLOAD:
        fail(f"{sf.name}: forbidden PII/PCI required payload fields {payload_req & FORBIDDEN_REQUIRED_PAYLOAD}")
    subjects_by_event[et] = entry
    topics_seen.add(topic)
if topics_seen != TOPICS:
    fail(f"topic set mismatch: {topics_seen ^ TOPICS}")

asyncapi = yaml.safe_load((ROOT / "asyncapi/ecom-events.asyncapi.yaml").read_text())
if not str(asyncapi.get("asyncapi", "")).startswith("2."):
    fail("asyncapi must be 2.x")
channels = asyncapi.get("channels", {})
if set(channels.keys()) != TOPICS:
    fail(f"asyncapi channels mismatch: {set(channels.keys()) ^ TOPICS}")
messages = asyncapi.get("components", {}).get("messages", {})
for et, entry in subjects_by_event.items():
    if et not in messages:
        fail(f"asyncapi missing message {et}")
        continue
    payload_ref = messages[et].get("payload", {}).get("$ref")
    if not payload_ref:
        fail(f"asyncapi message {et} missing payload ref")
        continue
    target = (ROOT / "asyncapi" / payload_ref).resolve()
    if target != (ROOT / entry["schemaFile"]).resolve():
        fail(f"asyncapi message {et} payload ref mismatch {payload_ref}")
    if not target.is_file():
        fail(f"asyncapi message {et} target missing {payload_ref}")
for channel in channels.values():
    for msg_ref in channel.get("subscribe", {}).get("message", {}).get("oneOf", []):
        ref = msg_ref.get("$ref", "")
        name = ref.split("/")[-1]
        if name not in messages:
            fail(f"asyncapi unresolved message ref {ref}")

for service, scopes in SERVICES.items():
    validate_openapi(ROOT / "openapi" / f"{service}.openapi.yaml", scopes)

if errors:
    for e in errors:
        print("FAIL:", e, file=sys.stderr)
    sys.exit(1)
print(f"OK: {len(SERVICES)} OpenAPI 3.1 contracts, {len(entries)} JSON schemas, {len(TOPICS)} AsyncAPI channels/subjects validated")
