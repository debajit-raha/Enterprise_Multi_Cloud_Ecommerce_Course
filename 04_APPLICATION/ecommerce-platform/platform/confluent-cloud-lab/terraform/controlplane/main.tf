# Disposable approval-gated lab data plane. Every cloud action remains
# NOT EXECUTED by this package. Apply only after the bootstrap root has been
# approved/applied and Vault-injected runtime credentials are present.

locals {
  topic_plan        = jsondecode(file("${path.module}/../../config/topic-plan.json"))
  identity_plan     = jsondecode(file("${path.module}/../../config/identity-acl-plan.json"))
  subjects_contract = jsondecode(file("${path.module}/../../../../contracts/subjects.json"))

  topics = {
    for topic in local.topic_plan.topics : topic.name => topic
  }

  service_accounts = {
    for account in local.identity_plan.serviceAccounts : account.key => account
  }

  acl_rows = {
    for acl in local.identity_plan.acls :
    "${acl.principalKey}|${acl.resourceType}|${acl.resourceName}|${acl.patternType}|${acl.operation}" => acl
  }

  subjects = {
    for subject in local.subjects_contract.subjects : subject.subject => subject
  }
}

resource "confluent_kafka_topic" "catalog" {
  for_each = local.topics

  topic_name       = each.value.name
  partitions_count = each.value.partitions
  config           = each.value.cloudConfig

  lifecycle {
    prevent_destroy = false
  }
}

resource "confluent_subject_config" "compatibility" {
  for_each = local.subjects

  subject_name        = each.key
  compatibility_level = "BACKWARD_TRANSITIVE"

  lifecycle {
    prevent_destroy = false
  }
}

resource "confluent_schema" "event" {
  for_each = local.subjects

  subject_name = each.key
  format       = "JSON"
  schema       = file("${path.module}/../../../../contracts/${each.value.schemaFile}")

  depends_on = [confluent_subject_config.compatibility]

  lifecycle {
    prevent_destroy = false
  }
}

resource "confluent_service_account" "runtime" {
  for_each = local.service_accounts

  display_name = each.value.displayName
  description  = each.value.description

  lifecycle {
    prevent_destroy = false
  }
}

resource "confluent_kafka_acl" "runtime" {
  for_each = local.acl_rows

  resource_type = each.value.resourceType
  resource_name = each.value.resourceName
  pattern_type  = each.value.patternType
  principal     = "User:${confluent_service_account.runtime[each.value.principalKey].id}"
  host          = each.value.host
  operation     = each.value.operation
  permission    = each.value.permission

  lifecycle {
    prevent_destroy = false
  }
}
