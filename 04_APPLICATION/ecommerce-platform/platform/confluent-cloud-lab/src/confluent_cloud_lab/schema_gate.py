"""Offline Schema Registry compatibility gate using repository schemas.

This reuses a compact JSON Schema draft 2020-12 subset and structural
BACKWARD_TRANSITIVE checks. It does not call Schema Registry, does not download
anything and does not claim full JSON Schema specification support.
"""

from __future__ import annotations

import copy
import json
import re
from dataclasses import dataclass
from datetime import datetime
from typing import Any

from .contracts import LabConfig
from .paths import CONTRACTS_ROOT

UUID_PATTERN = re.compile(
    r"^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}$"
)
DATE_TIME_PATTERN = re.compile(
    r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:\d{2})$"
)
SUBJECT_PATTERN = re.compile(r"^(?P<topic>ecom\.[a-z0-9.]+\.v1)-(?P<event>[a-z0-9_.]+\.v1)-value$")


@dataclass(frozen=True)
class CompatibilityResult:
    compatible: bool
    reasons: tuple[str, ...]


class IncompatibleSchemaError(ValueError):
    def __init__(self, subject: str, version: int, reasons: tuple[str, ...]) -> None:
        self.subject = subject
        self.version = version
        self.reasons = reasons
        joined = "; ".join(reasons)
        super().__init__(f"subject {subject} rejected against version {version}: {joined}")


def _json_type(value: Any) -> str:
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "boolean"
    if isinstance(value, int):
        return "integer"
    if isinstance(value, float):
        return "number"
    if isinstance(value, str):
        return "string"
    if isinstance(value, list):
        return "array"
    if isinstance(value, dict):
        return "object"
    return "unknown"


def _matches_type(value: Any, expected: str) -> bool:
    actual = _json_type(value)
    if expected == "number":
        return actual in {"integer", "number"}
    if expected == "integer":
        return actual == "integer"
    return actual == expected


def _schema_types(schema: dict[str, Any]) -> list[str]:
    declared = schema.get("type")
    if declared is None:
        return []
    if isinstance(declared, str):
        return [declared]
    if isinstance(declared, list):
        return [item for item in declared if isinstance(item, str)]
    return []


def validate_instance(instance: Any, schema: dict[str, Any], path: str = "$") -> list[str]:
    errors: list[str] = []
    if not isinstance(schema, dict):
        return errors
    if "const" in schema and instance != schema["const"]:
        errors.append(f"{path}: expected const {schema['const']!r}, got {instance!r}")
    if "enum" in schema and instance not in schema["enum"]:
        errors.append(f"{path}: value {instance!r} not in enum {schema['enum']!r}")
    allowed_types = _schema_types(schema)
    if allowed_types and not any(_matches_type(instance, item) for item in allowed_types):
        errors.append(f"{path}: expected type {allowed_types}, got {_json_type(instance)}")
        return errors
    if isinstance(instance, dict):
        for required in schema.get("required", []):
            if required not in instance:
                errors.append(f"{path}: missing required property {required}")
        properties = schema.get("properties", {})
        additional = schema.get("additionalProperties", True)
        for key, value in instance.items():
            if key in properties:
                errors.extend(validate_instance(value, properties[key], f"{path}.{key}"))
            elif additional is False:
                errors.append(f"{path}: unexpected additional property {key}")
            elif isinstance(additional, dict):
                errors.extend(validate_instance(value, additional, f"{path}.{key}"))
    if isinstance(instance, list):
        item_schema = schema.get("items")
        if isinstance(item_schema, dict):
            for index, item in enumerate(instance):
                errors.extend(validate_instance(item, item_schema, f"{path}[{index}]"))
        if "minItems" in schema and len(instance) < schema["minItems"]:
            errors.append(f"{path}: expected at least {schema['minItems']} items")
    if isinstance(instance, str):
        if "minLength" in schema and len(instance) < schema["minLength"]:
            errors.append(f"{path}: length below minLength {schema['minLength']}")
        if "maxLength" in schema and len(instance) > schema["maxLength"]:
            errors.append(f"{path}: length above maxLength {schema['maxLength']}")
        declared_format = schema.get("format")
        if declared_format == "uuid" and not UUID_PATTERN.match(instance):
            errors.append(f"{path}: invalid uuid format")
        elif declared_format == "date-time":
            if not DATE_TIME_PATTERN.match(instance):
                errors.append(f"{path}: invalid date-time format")
            else:
                try:
                    datetime.fromisoformat(instance.replace("Z", "+00:00"))
                except ValueError:
                    errors.append(f"{path}: invalid date-time value")
    if isinstance(instance, (int, float)) and not isinstance(instance, bool):
        if "minimum" in schema and instance < schema["minimum"]:
            errors.append(f"{path}: value below minimum {schema['minimum']}")
        if "maximum" in schema and instance > schema["maximum"]:
            errors.append(f"{path}: value above maximum {schema['maximum']}")
    return errors


def _value_valid_for_schema(value: Any, schema: dict[str, Any]) -> bool:
    return not validate_instance(value, schema)


def _check_compatible(previous: dict[str, Any], candidate: dict[str, Any], path: str) -> list[str]:
    reasons: list[str] = []
    previous_const = previous.get("const", _MISSING)
    candidate_const = candidate.get("const", _MISSING)
    if previous_const is not _MISSING:
        if candidate_const is not _MISSING:
            if candidate_const != previous_const:
                reasons.append(
                    f"{path}: const changed from {previous_const!r} to {candidate_const!r}"
                )
        elif not _value_valid_for_schema(previous_const, candidate):
            reasons.append(f"{path}: candidate no longer accepts previous const {previous_const!r}")
    elif candidate_const is not _MISSING:
        reasons.append(f"{path}: candidate adds const {candidate_const!r} narrowing values")

    previous_enum = previous.get("enum")
    candidate_enum = candidate.get("enum")
    if isinstance(previous_enum, list):
        if isinstance(candidate_enum, list):
            removed = [item for item in previous_enum if item not in candidate_enum]
            if removed:
                reasons.append(f"{path}: candidate removes enum values {removed!r}")
        else:
            for item in previous_enum:
                if not _value_valid_for_schema(item, candidate):
                    reasons.append(f"{path}: candidate rejects previous enum value {item!r}")
    elif isinstance(candidate_enum, list):
        reasons.append(f"{path}: candidate adds enum narrowing accepted values")

    previous_types = _schema_types(previous)
    candidate_types = _schema_types(candidate)
    if previous_types and candidate_types:
        missing_types = [item for item in previous_types if item not in candidate_types]
        if missing_types:
            reasons.append(f"{path}: candidate removes accepted types {missing_types!r}")
    elif not previous_types and candidate_types:
        reasons.append(f"{path}: candidate adds type restriction {candidate_types!r}")

    if isinstance(previous.get("properties"), dict) or isinstance(candidate.get("properties"), dict):
        previous_required = set(previous.get("required", []))
        candidate_required = set(candidate.get("required", []))
        new_required = sorted(candidate_required - previous_required)
        if new_required:
            reasons.append(f"{path}: candidate adds required properties {new_required}")
        previous_props = previous.get("properties", {})
        candidate_props = candidate.get("properties", {})
        for key, previous_prop in previous_props.items():
            if key in candidate_props:
                reasons.extend(
                    _check_compatible(previous_prop, candidate_props[key], f"{path}.{key}")
                )
            elif candidate.get("additionalProperties", True) is False:
                reasons.append(
                    f"{path}: candidate forbids additional properties and drops {key}"
                )
        previous_additional = previous.get("additionalProperties", True)
        candidate_additional = candidate.get("additionalProperties", True)
        if candidate_additional is False and previous_additional is not False:
            reasons.append(f"{path}: candidate changes additionalProperties to false")
        elif isinstance(candidate_additional, dict) and previous_additional is True:
            reasons.append(f"{path}: candidate restricts additionalProperties to a schema")
        elif isinstance(candidate_additional, dict) and isinstance(previous_additional, dict):
            reasons.extend(
                _check_compatible(previous_additional, candidate_additional, f"{path}.*")
            )

    if "items" in previous or "items" in candidate:
        previous_items = previous.get("items")
        candidate_items = candidate.get("items")
        if isinstance(previous_items, dict) and isinstance(candidate_items, dict):
            reasons.extend(_check_compatible(previous_items, candidate_items, f"{path}[]"))
        elif previous_items is None and isinstance(candidate_items, dict):
            reasons.append(f"{path}: candidate adds array item schema restriction")

    if isinstance(previous.get("minLength"), int):
        if candidate.get("minLength") is None:
            pass
        elif candidate["minLength"] > previous["minLength"]:
            reasons.append(f"{path}: candidate increases minLength")
    elif isinstance(candidate.get("minLength"), int):
        reasons.append(f"{path}: candidate adds minLength restriction")

    if isinstance(previous.get("maxLength"), int):
        if candidate.get("maxLength") is None:
            pass
        elif candidate["maxLength"] < previous["maxLength"]:
            reasons.append(f"{path}: candidate decreases maxLength")
    elif isinstance(candidate.get("maxLength"), int):
        reasons.append(f"{path}: candidate adds maxLength restriction")

    if isinstance(previous.get("minimum"), (int, float)):
        if candidate.get("minimum") is None:
            pass
        elif candidate["minimum"] > previous["minimum"]:
            reasons.append(f"{path}: candidate increases minimum")
    elif isinstance(candidate.get("minimum"), (int, float)):
        reasons.append(f"{path}: candidate adds minimum restriction")

    if isinstance(previous.get("maximum"), (int, float)):
        if candidate.get("maximum") is None:
            pass
        elif candidate["maximum"] < previous["maximum"]:
            reasons.append(f"{path}: candidate decreases maximum")
    elif isinstance(candidate.get("maximum"), (int, float)):
        reasons.append(f"{path}: candidate adds maximum restriction")

    previous_format = previous.get("format")
    candidate_format = candidate.get("format")
    if previous_format is None and candidate_format is not None:
        reasons.append(f"{path}: candidate adds format restriction {candidate_format}")
    elif previous_format is not None and candidate_format is not None:
        if previous_format != candidate_format:
            reasons.append(f"{path}: format changed from {previous_format} to {candidate_format}")
    return reasons


_MISSING = object()


def check_backward_compatibility(
    previous: dict[str, Any], candidate: dict[str, Any]
) -> CompatibilityResult:
    reasons = tuple(_check_compatible(previous, candidate, "$"))
    return CompatibilityResult(compatible=not reasons, reasons=reasons)


class InMemorySchemaRegistry:
    """Subject/version registry enforcing a compatibility policy offline."""

    def __init__(self, compatibility: str = "BACKWARD_TRANSITIVE") -> None:
        if compatibility not in {"BACKWARD", "BACKWARD_TRANSITIVE"}:
            raise ValueError(f"unsupported compatibility policy: {compatibility}")
        self.compatibility = compatibility
        self._versions: dict[str, list[dict[str, Any]]] = {}

    def versions(self, subject: str) -> int:
        return len(self._versions.get(subject, []))

    def history(self, subject: str) -> list[dict[str, Any]]:
        return copy.deepcopy(self._versions.get(subject, []))

    def register(self, subject: str, schema: dict[str, Any]) -> int:
        existing = self._versions.get(subject, [])
        if self.compatibility == "BACKWARD_TRANSITIVE":
            for version_number, previous in enumerate(existing, start=1):
                result = check_backward_compatibility(previous, schema)
                if not result.compatible:
                    raise IncompatibleSchemaError(subject, version_number, result.reasons)
        elif existing:
            result = check_backward_compatibility(existing[-1], schema)
            if not result.compatible:
                raise IncompatibleSchemaError(subject, len(existing), result.reasons)
        updated = existing + [copy.deepcopy(schema)]
        self._versions[subject] = updated
        return len(updated)


def build_case_pair(base: dict[str, Any], case_name: str) -> tuple[dict[str, Any], dict[str, Any]]:
    """Return (previous, candidate) schemas for one configured evolution case."""

    previous = copy.deepcopy(base)
    candidate = copy.deepcopy(base)
    properties = candidate.setdefault("properties", {})
    required = candidate.setdefault("required", [])
    if case_name == "additive_optional_field":
        properties["labCorrelationNote"] = {"type": "string", "maxLength": 128}
    elif case_name == "widen_string_to_string_or_null":
        target = properties["correlationId"]
        target["type"] = ["string", "null"]
    elif case_name == "add_required_field":
        properties["labRequiredField"] = {"type": "string", "minLength": 1}
        if "labRequiredField" not in required:
            required.append("labRequiredField")
    elif case_name == "remove_required_field":
        removed = required.pop()
        if removed not in properties:
            properties[removed] = {"type": "string"}
    elif case_name == "narrow_type_to_integer":
        target = properties["aggregateId"]
        target.pop("minLength", None)
        target["type"] = "integer"
    elif case_name == "change_const":
        properties["producer"]["const"] = "other-service"
    elif case_name == "remove_enum_value":
        previous.setdefault("properties", {})["labMode"] = {
            "type": "string",
            "enum": ["alpha", "beta"],
        }
        candidate.setdefault("properties", {})["labMode"] = {
            "type": "string",
            "enum": ["alpha"],
        }
    elif case_name == "forbid_additional_properties":
        candidate["additionalProperties"] = False
    else:
        raise ValueError(f"unknown evolution case: {case_name}")
    return previous, candidate


def _load_schema(subject: dict[str, Any]) -> dict[str, Any]:
    path = CONTRACTS_ROOT / subject["schemaFile"]
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def evaluate_schema_gate(config: LabConfig) -> dict[str, Any]:
    subjects = config.subjects_contract.get("subjects", [])
    registry = InMemorySchemaRegistry(config.schema_gate.get("compatibility", "BACKWARD_TRANSITIVE"))
    errors: list[str] = []
    registered = 0
    for subject in subjects:
        name = subject["subject"]
        match = SUBJECT_PATTERN.match(name)
        if not match:
            errors.append(f"subject does not follow <topic>-<eventType>-value: {name}")
        if match and match.group("topic") != subject.get("topic"):
            errors.append(f"subject {name} topic mismatch")
        schema = _load_schema(subject)
        if schema.get("type") != "object":
            errors.append(f"schema {name} is not an object schema")
        try:
            version = registry.register(name, schema)
        except IncompatibleSchemaError as exc:
            errors.append(str(exc))
        else:
            if version != 1:
                errors.append(f"base schema {name} expected version 1, got {version}")
            else:
                registered += 1

    representative = "ecom.orders.v1-orders.order.placed.v1-value"
    base_entry = next(
        (entry for entry in subjects if entry["subject"] == representative),
        subjects[0] if subjects else None,
    )
    outcomes: list[dict[str, Any]] = []
    if base_entry is not None:
        base_schema = _load_schema(base_entry)
        for case in config.schema_gate.get("cases", []):
            name = case["name"]
            expected = case["expected"]
            previous, candidate = build_case_pair(base_schema, name)
            test_registry = InMemorySchemaRegistry("BACKWARD_TRANSITIVE")
            test_registry.register(representative, previous)
            before = test_registry.versions(representative)
            try:
                test_registry.register(representative, candidate)
            except IncompatibleSchemaError as exc:
                observed = "BREAKING"
                reasons = list(exc.reasons)
                rejected = True
            else:
                observed = "COMPATIBLE"
                reasons = []
                rejected = False
            after = test_registry.versions(representative)
            if observed != expected:
                errors.append(
                    f"evolution case {name}: expected {expected}, observed {observed}"
                )
            if expected == "BREAKING" and (not rejected or after != before):
                errors.append(f"breaking case {name} advanced registry version")
            if expected == "COMPATIBLE" and (rejected or after != before + 1):
                errors.append(f"compatible case {name} was not accepted as one new version")
            outcomes.append({
                "name": name,
                "expected": expected,
                "observed": observed,
                "rejected": rejected,
                "versionBefore": before,
                "versionAfter": after,
                "reasons": reasons,
            })
    compatible_count = sum(1 for item in outcomes if item["observed"] == "COMPATIBLE")
    breaking_count = sum(1 for item in outcomes if item["observed"] == "BREAKING")
    return {
        "status": "VERIFIED_LOCAL_SCHEMA_GATE" if not errors else "FAILED",
        "cloudActions": "NOT EXECUTED",
        "subjectCount": len(subjects),
        "subjectsRegistered": registered,
        "compatibleCount": compatible_count,
        "breakingCount": breaking_count,
        "representativeSubject": representative,
        "cases": outcomes,
        "errors": errors,
        "caveat": (
            "Offline structural compatibility on the repository JSON Schema subset only; "
            "no Schema Registry call, HTTP 409 response, soft-delete call or subject listing was executed."
        ),
    }
