output "topic_names" {
  description = "Explicitly declared catalog topic names; no cloud resource exists until an approved apply (NOT EXECUTED)."
  value       = sort(keys(confluent_kafka_topic.catalog))
}

output "subject_names" {
  description = "Explicitly declared Schema Registry subject names; no cloud resource exists until an approved apply (NOT EXECUTED)."
  value       = sort(keys(confluent_subject_config.compatibility))
}

output "service_account_count" {
  description = "Number of least-privilege runtime service accounts declared (no API keys generated or output)."
  value       = length(confluent_service_account.runtime)
}

output "acl_count" {
  description = "Number of explicit Kafka ACL rows declared (all ALLOW, no wildcard topics)."
  value       = length(confluent_kafka_acl.runtime)
}
