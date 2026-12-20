output "environment_id" {
  description = "Approval-gated Confluent Cloud environment identifier; available only after an approved apply (NOT EXECUTED)."
  value       = confluent_environment.lab.id
}

output "cluster_id" {
  description = "Approval-gated Confluent Cloud Kafka cluster identifier; available only after an approved apply (NOT EXECUTED)."
  value       = confluent_kafka_cluster.primary.id
}

output "cluster_rest_endpoint" {
  description = "Approval-gated Kafka REST endpoint; feed into controlplane provider environment at approved runtime."
  value       = confluent_kafka_cluster.primary.rest_endpoint
}

output "private_network_id" {
  description = "Conditional private network identifier when private networking is explicitly enabled (NOT EXECUTED)."
  value       = length(confluent_network.private) > 0 ? confluent_network.private[0].id : null
}

output "private_link_attachment_id" {
  description = "Conditional PrivateLink attachment identifier when explicitly enabled (NOT EXECUTED)."
  value       = length(confluent_private_link_attachment.lab) > 0 ? confluent_private_link_attachment.lab[0].id : null
}

output "peering_id" {
  description = "Conditional peering identifier when explicitly enabled (NOT EXECUTED)."
  value       = length(confluent_peering.lab) > 0 ? confluent_peering.lab[0].id : null
}
