"""Portable contracts and Azure provider-native adapter implementations.

This package contains provider-neutral port definitions plus Azure-oriented
adapters that run against injected fake transports in local contract tests.
No live network transport, Azure credential or cloud call is included.
"""

from .contracts import (
    AccessToken,
    AdapterValidationError,
    CloudExecutionBlocked,
    IdentityDescriptor,
    IntegrityError,
    MessageBusPort,
    NotFoundError,
    ObjectStoragePort,
    ProviderResponseError,
    ReceivedMessage,
    StoredObject,
    TelemetryEvent,
    TelemetryPort,
    TokenProvider,
)

__all__ = [
    "AccessToken",
    "AdapterValidationError",
    "CloudExecutionBlocked",
    "IdentityDescriptor",
    "IntegrityError",
    "MessageBusPort",
    "NotFoundError",
    "ObjectStoragePort",
    "ProviderResponseError",
    "ReceivedMessage",
    "StoredObject",
    "TelemetryEvent",
    "TelemetryPort",
    "TokenProvider",
]
