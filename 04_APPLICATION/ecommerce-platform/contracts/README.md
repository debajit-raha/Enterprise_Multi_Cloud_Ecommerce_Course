# Contracts — OpenAPI, AsyncAPI, JSON Schema and Schema Registry

This directory is the source of truth for API and event contracts. Contracts are committed to Git
before deployment; Schema Registry is a runtime compatibility gate, not the source of truth.

## Layout

```text
contracts/
├── openapi/           # OpenAPI 3.1 contracts for all eight services
├── asyncapi/          # AsyncAPI 2.6 event contract document
├── schemas/events/    # JSON Schema (draft 2020-12) per event envelope/payload
├── subjects.json      # Subject naming and BACKWARD_TRANSITIVE compatibility catalogue
├── compose.yaml       # Local real Apache Kafka 4.4.0 + Confluent Schema Registry 8.4.1
├── requirements.txt   # PyYAML pin for validation scripts
└── scripts/
    ├── validate_contracts.py       # Offline structural validation
    ├── verify_schema_registry.py   # Real Schema Registry registration/compatibility test
    └── verify-schema-registry.sh   # Starts compose, verifies broker + registry, cleans up
