"""Offline reference 62 Confluent Cloud lab package.

Everything here is deterministic local validation and plan generation. No
Confluent Cloud, Terraform init/validate/plan/apply/destroy, Schema Registry,
Kafka broker, connector or billing API is called, and no credential or state
file is read or written.
"""

__all__ = ["__version__"]
__version__ = "1.0.0"
