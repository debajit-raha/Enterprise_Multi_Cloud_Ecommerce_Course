"""Topic configuration and replication/ISR teaching simulators.

These functions validate repository catalog values and model acks/min.insync.replicas
outcomes deterministically. No broker is contacted and no configuration is applied.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class TopicConfig:
    name: str
    partitions: int
    replication_factor: int
    min_insync_replicas: int
    retention_ms: int
    cleanup_policy: str


def _check(name: str, passed: bool, detail: str) -> dict[str, Any]:
    return {"name": name, "passed": bool(passed), "detail": detail}


def _positive_int(value: Any) -> bool:
    return isinstance(value, int) and not isinstance(value, bool) and value > 0


def validate_topic_config(
    config: TopicConfig,
    broker_count: int = 3,
    event_topic: bool = False,
    production: bool = False,
) -> list[str]:
    """Return structural and repository-policy errors for a topic config."""

    errors: list[str] = []
    if not config.name.strip():
        errors.append("topic name must not be empty")
    if not _positive_int(config.partitions):
        errors.append("partitions must be positive")
    if not _positive_int(config.replication_factor):
        errors.append("replication_factor must be positive")
    elif config.replication_factor > broker_count:
        errors.append(
            f"replication_factor {config.replication_factor} exceeds broker_count {broker_count}"
        )
    if not _positive_int(config.min_insync_replicas):
        errors.append("min.insync.replicas must be positive")
    elif (
        _positive_int(config.replication_factor)
        and config.min_insync_replicas > config.replication_factor
    ):
        errors.append("min.insync.replicas cannot exceed replication_factor")
    if not _positive_int(config.retention_ms):
        errors.append("retention.ms must be positive for the disposable lab")
    if config.cleanup_policy not in {"delete", "compact", "compact,delete"}:
        errors.append("cleanup.policy must be delete, compact or compact,delete")
    if event_topic and "compact" in config.cleanup_policy:
        errors.append("repository event topics must use delete cleanup, not compaction")
    if production:
        if config.replication_factor < 3:
            errors.append("production proposal must use replication_factor 3")
        if config.min_insync_replicas < 2:
            errors.append("production proposal must use min.insync.replicas at least 2")
    return errors


def write_outcome(
    config: TopicConfig,
    lost_brokers: int,
    acks: str,
) -> dict[str, Any]:
    """Model broker-loss availability for acks=0/1/all with distinct replicas."""

    if lost_brokers < 0 or lost_brokers > config.replication_factor:
        raise ValueError("lost_brokers must be between 0 and replication_factor")
    alive = config.replication_factor - lost_brokers
    under_replicated = alive < config.replication_factor
    if alive <= 0:
        return {
            "accepted": False,
            "durable": False,
            "risk": "all replicas lost",
            "alive_replicas": 0,
            "under_replicated": True,
        }
    if acks == "0":
        return {
            "accepted": True,
            "durable": False,
            "risk": "accepted without broker acknowledgement",
            "alive_replicas": alive,
            "under_replicated": under_replicated,
        }
    if acks == "1":
        return {
            "accepted": True,
            "durable": False,
            "risk": "leader acknowledgement only; leader loss can lose data",
            "alive_replicas": alive,
            "under_replicated": under_replicated,
        }
    if acks == "all":
        accepted = alive >= config.min_insync_replicas
        return {
            "accepted": accepted,
            "durable": accepted,
            "risk": "" if accepted else "ISR below min.insync.replicas",
            "alive_replicas": alive,
            "under_replicated": under_replicated,
        }
    raise ValueError("acks must be 0, 1 or all")


def _catalog_topic_config(topic: dict[str, Any], local: bool) -> TopicConfig:
    replication = topic["local"] if local else topic["productionProposal"]
    return TopicConfig(
        name=str(topic["name"]),
        partitions=int(topic["partitions"]),
        replication_factor=int(replication["replicationFactor"]),
        min_insync_replicas=int(replication["minInsyncReplicas"]),
        retention_ms=int(topic["retentionMs"]),
        cleanup_policy=str(topic["cleanupPolicy"]),
    )


def topic_config_drill(reference_catalog: dict[str, Any]) -> list[dict[str, Any]]:
    topics = reference_catalog.get("topics", [])
    event_topics = [topic for topic in topics if topic.get("kind") == "event"]
    dlq_topics = [topic for topic in topics if topic.get("kind") == "dlq"]
    configs = []
    validation_errors: list[str] = []
    for topic in topics:
        for local in (True, False):
            config = _catalog_topic_config(topic, local=local)
            configs.append(config)
            validation_errors.extend(
                validate_topic_config(
                    config,
                    broker_count=1 if local else 3,
                    event_topic=topic.get("kind") == "event",
                    production=not local,
                )
            )
    event_partitions = sum(int(topic["partitions"]) for topic in event_topics)
    dlq_partitions = sum(int(topic["partitions"]) for topic in dlq_topics)
    invalid_isr = TopicConfig("bad-isr", 3, 3, 4, 1000, "delete")
    too_many_replicas = TopicConfig("bad-rf", 3, 4, 2, 1000, "delete")
    compact_event = TopicConfig("ecom.orders.v1", 12, 3, 2, 1000, "compact")
    zero_retention = TopicConfig("ecom.orders.v1", 12, 3, 2, 0, "delete")
    return [
        _check(
            "catalog_counts",
            len(topics) == 11 and len(event_topics) == 8 and len(dlq_topics) == 3,
            f"topics={len(topics)} event={len(event_topics)} dlq={len(dlq_topics)}",
        ),
        _check(
            "catalog_configs_valid",
            not validation_errors and len(configs) == 22,
            f"validated {len(configs)} local/production configs; errors={validation_errors[:3]}",
        ),
        _check(
            "partition_total",
            len(topics) == 11 and event_partitions == 57 and dlq_partitions == 9 and event_partitions + dlq_partitions == 66,
            f"event={event_partitions} dlq={dlq_partitions} total={event_partitions + dlq_partitions}",
        ),
        _check(
            "delete_cleanup_everywhere",
            bool(topics) and all(topic.get("cleanupPolicy") == "delete" for topic in topics),
            "all 11 repository catalog topics remain cleanup.policy=delete",
        ),
        _check(
            "positive_retention",
            bool(topics) and all(int(topic.get("retentionMs", 0)) > 0 for topic in topics),
            "every catalog topic has positive retention.ms",
        ),
        _check(
            "reject_min_isr_above_rf",
            bool(validate_topic_config(invalid_isr, broker_count=3)),
            "min.insync.replicas=4 with replication_factor=3 rejected",
        ),
        _check(
            "reject_rf_above_brokers",
            bool(validate_topic_config(too_many_replicas, broker_count=3)),
            "replication_factor=4 with broker_count=3 rejected",
        ),
        _check(
            "reject_event_compaction_and_zero_retention",
            bool(validate_topic_config(compact_event, event_topic=True))
            and bool(validate_topic_config(zero_retention)),
            "event-topic compaction and zero retention both rejected",
        ),
    ]


def replication_drill(reference_catalog: dict[str, Any]) -> list[dict[str, Any]]:
    production = TopicConfig("ecom.orders.v1", 12, 3, 2, 1209600000, "delete")
    all_alive = write_outcome(production, lost_brokers=0, acks="all")
    one_lost = write_outcome(production, lost_brokers=1, acks="all")
    two_lost_all = write_outcome(production, lost_brokers=2, acks="all")
    two_lost_one = write_outcome(production, lost_brokers=2, acks="1")
    two_lost_zero = write_outcome(production, lost_brokers=2, acks="0")
    strict = TopicConfig("ecom.orders.v1", 12, 3, 3, 1209600000, "delete")
    strict_one_lost = write_outcome(strict, lost_brokers=1, acks="all")
    unsafe_min_isr = TopicConfig("ecom.orders.v1", 12, 3, 1, 1209600000, "delete")
    guardrails = reference_catalog.get("productionGuardrails", {})
    return [
        _check(
            "all_alive_acks_all",
            all_alive["accepted"] and all_alive["durable"],
            f"alive={all_alive['alive_replicas']} accepted={all_alive['accepted']}",
        ),
        _check(
            "one_lost_acks_all",
            one_lost["accepted"] and one_lost["durable"] and one_lost["under_replicated"],
            f"alive={one_lost['alive_replicas']} under_replicated={one_lost['under_replicated']}",
        ),
        _check(
            "two_lost_acks_all_rejected",
            not two_lost_all["accepted"] and not two_lost_all["durable"],
            f"alive={two_lost_all['alive_replicas']} risk={two_lost_all['risk']}",
        ),
        _check(
            "two_lost_acks_one_risk",
            two_lost_one["accepted"] and not two_lost_one["durable"],
            f"accepted={two_lost_one['accepted']} risk={two_lost_one['risk']}",
        ),
        _check(
            "two_lost_acks_zero_risk",
            two_lost_zero["accepted"] and not two_lost_zero["durable"],
            f"accepted={two_lost_zero['accepted']} risk={two_lost_zero['risk']}",
        ),
        _check(
            "min_isr_three_rejects_one_loss",
            not strict_one_lost["accepted"],
            f"RF3/minISR3 after one loss: accepted={strict_one_lost['accepted']}",
        ),
        _check(
            "production_guardrail_validation",
            not validate_topic_config(production, production=True)
            and bool(validate_topic_config(unsafe_min_isr, production=True)),
            "RF3/minISR2 accepted and RF3/minISR1 rejected for production proposal",
        ),
        _check(
            "catalog_guardrail_flags",
            guardrails.get("autoCreateTopicsEnabled") is False
            and guardrails.get("replicationFactor") == 3
            and guardrails.get("minInsyncReplicas") == 2
            and guardrails.get("producerAcks") == "all"
            and guardrails.get("producerIdempotence") is True
            and guardrails.get("uncleanLeaderElection") is False,
            "production guardrails keep auto-create off, RF3/minISR2, acks=all, idempotence and unclean leader election off",
        ),
    ]
