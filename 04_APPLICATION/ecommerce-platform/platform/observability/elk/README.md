# ELK / Kibana observability artifacts (reference 48)

These files are offline-validated configuration for the local logging profile in
`platform/observability/compose.yaml` (`--profile logging`). No managed ELK/OpenSearch cluster is
created by Terraform; this is the local visualization lab paired with reference 39/47.

- `logstash.conf` parses ECS JSON logs, copies `service.name`/`log.level`/`traceId`/`spanId`/
  `correlationId`, redacts Bearer/JWT/email/card/token query values and drops full stack traces before
  indexing into `ecommerce-logs-YYYY.MM.dd`.
- `filebeat.yml` tails mounted ECS JSON log files and ships to Logstash.
- `kibana-saved-objects.ndjson` contains the `ecommerce-logs-*` index pattern and 8 saved searches
  (errors, auth failures, trace, correlationId, checkout saga failures, invoice quarantine/storage,
  DLQ/retry, redaction audit). Import with:
  `curl -sS -X POST "http://127.0.0.1:5601/api/saved_objects/_import?overwrite=true" -H "kbn-xsrf: true" -F file=@platform/observability/elk/kibana-saved-objects.ndjson`
  (only after starting `docker compose -f platform/observability/compose.yaml --profile logging up -d`,
  which is a human local lab action; not run by the reference 48 authoring validation unless explicitly
  executed and recorded).
- No secrets/tokens/PII/customer data may be placed in saved searches, dashboards or evidence.
