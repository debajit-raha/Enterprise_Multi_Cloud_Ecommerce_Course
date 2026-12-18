"""Portable contracts and candidate Google Cloud provider-native adapters.

This package contains provider-neutral port definitions plus GCP-oriented
adapters that run against injected fake transports in local contract tests.
No live network transport, Google credential, ADC file or cloud call is included.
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
