"""Focused JSON Schema validation and backward-compatibility checks.

The repository event schemas use a compact JSON Schema draft 2020-12 subset:
type, required, properties, additionalProperties, const, enum, items,
minLength, minimum, format uuid/date-time. This module implements that subset
plus a structural BACKWARD_TRANSITIVE compatibility check. It does not call a
real Schema Registry and does not claim full JSON Schema specification support.
"""

from __future__ import annotations

import copy
import re
from dataclasses import dataclass
from datetime import datetime
from typing import Any

UUID_PATTERN = re.compile(
    r"^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}$"
)
DATE_TIME_PATTERN = re.compile(
    r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:\d{2})$"
)


@dataclass(frozen=True)
class CompatibilityResult:
    """Result of checking a candidate schema against a previous schema."""

    compatible: bool
    reasons: tuple[str, ...]


class IncompatibleSchemaError(ValueError):
    """Raised by the in-memory registry when compatibility is violated."""

    def __init__(self, subject: str, version: int, reasons: tuple[str, ...]) -> None:
        self.subject = subject
        self.version = version
        self.reasons = reasons
        joined = "; ".join(reasons)
        super().__init__(
            f"subject {subject} rejected against version {version}: {joined}"
        )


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


def validate_instance(
    instance: Any, schema: dict[str, Any], path: str = "$"
) -> list[str]:
    """Return a list of validation errors for the supported JSON Schema subset."""

    errors: list[str] = []
    if not isinstance(schema, dict):
        return errors

    if "const" in schema and instance != schema["const"]:
        errors.append(f"{path}: expected const {schema['const']!r}, got {instance!r}")
    if "enum" in schema and instance not in schema["enum"]:
        errors.append(f"{path}: value {instance!r} not in enum {schema['enum']!r}")

    allowed_types = _schema_types(schema)
    if allowed_types and not any(_matches_type(instance, item) for item in allowed_types):
        errors.append(
            f"{path}: expected type {allowed_types}, got {_json_type(instance)}"
        )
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


def _check_compatible(
    previous: dict[str, Any], candidate: dict[str, Any], path: str
) -> list[str]:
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
            reasons.append(
                f"{path}: candidate no longer accepts previous const {previous_const!r}"
            )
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
                    reasons.append(
                        f"{path}: candidate rejects previous enum value {item!r}"
                    )
    elif isinstance(candidate_enum, list):
        reasons.append(f"{path}: candidate adds enum narrowing accepted values")

    previous_types = _schema_types(previous)
    candidate_types = _schema_types(candidate)
    if previous_types and candidate_types:
        missing_types = [item for item in previous_types if item not in candidate_types]
        if missing_types:
            reasons.append(
                f"{path}: candidate removes accepted types {missing_types!r}"
            )
    elif not previous_types and candidate_types:
        reasons.append(f"{path}: candidate adds type restriction {candidate_types!r}")

    if isinstance(previous.get("properties"), dict) or isinstance(
        candidate.get("properties"), dict
    ):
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
                    _check_compatible(
                        previous_prop, candidate_props[key], f"{path}.{key}"
                    )
                )
            elif candidate.get("additionalProperties", True) is False:
                reasons.append(
                    f"{path}: candidate forbids additional properties and drops {key}"
                )
        previous_additional = previous.get("additionalProperties", True)
        candidate_additional = candidate.get("additionalProperties", True)
        if candidate_additional is False and previous_additional is not False:
            reasons.append(
                f"{path}: candidate changes additionalProperties to false"
            )
        elif isinstance(candidate_additional, dict) and previous_additional is True:
            reasons.append(
                f"{path}: candidate restricts additionalProperties to a schema"
            )
        elif isinstance(candidate_additional, dict) and isinstance(
            previous_additional, dict
        ):
            reasons.extend(
                _check_compatible(
                    previous_additional, candidate_additional, f"{path}.*"
                )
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
            reasons.append(
                f"{path}: format changed from {previous_format} to {candidate_format}"
            )
    return reasons


_MISSING = object()


def check_backward_compatibility(
    previous: dict[str, Any], candidate: dict[str, Any]
) -> CompatibilityResult:
    """Check that candidate accepts every value accepted by previous."""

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
                    raise IncompatibleSchemaError(
                        subject, version_number, result.reasons
                    )
        elif existing:
            result = check_backward_compatibility(existing[-1], schema)
            if not result.compatible:
                raise IncompatibleSchemaError(
                    subject, len(existing), result.reasons
                )
        updated = existing + [copy.deepcopy(schema)]
        self._versions[subject] = updated
        return len(updated)
