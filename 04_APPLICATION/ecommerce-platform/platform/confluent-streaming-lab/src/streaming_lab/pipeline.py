"""In-memory event log and deterministic streaming pipeline simulations.

These classes model the semantics exercised by the repository (partitioned
append-only log, key-based ordering, consumer offsets, outbox relay retry and
log compaction). They are teaching simulations: no Kafka broker, Schema
Registry or network socket is contacted.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from .partitions import partition_for


@dataclass(frozen=True)
class StoredRecord:
    topic: str
    partition: int
    offset: int
    key: str
    value: str
    headers: dict[str, str] = field(default_factory=dict)
    tombstone: bool = False


class EventLog:
    """Partitioned append-only in-memory log with per-partition offsets."""

    def __init__(self) -> None:
        self._topics: dict[str, list[list[StoredRecord]]] = {}

    def ensure_topic(self, topic: str, partitions: int) -> None:
        if partitions <= 0:
            raise ValueError("partitions must be positive")
        if topic not in self._topics:
            self._topics[topic] = [[] for _ in range(partitions)]
        elif len(self._topics[topic]) != partitions:
            raise ValueError(
                f"topic {topic} already has {len(self._topics[topic])} partitions"
            )

    def partitions(self, topic: str) -> int:
        return len(self._topics[topic])

    def topics(self) -> list[str]:
        return sorted(self._topics)

    def append(
        self,
        topic: str,
        key: str,
        value: str,
        headers: dict[str, str] | None = None,
        partition: int | None = None,
        tombstone: bool = False,
        partitions: int = 1,
    ) -> StoredRecord:
        if topic not in self._topics:
            self.ensure_topic(topic, partitions)
        partition_count = len(self._topics[topic])
        selected = (
            partition_for(key, partition_count)
            if partition is None
            else partition
        )
        if selected < 0 or selected >= partition_count:
            raise ValueError(f"partition {selected} out of range for {topic}")
        bucket = self._topics[topic][selected]
        record = StoredRecord(
            topic=topic,
            partition=selected,
            offset=len(bucket),
            key=key,
            value=value,
            headers=dict(headers or {}),
            tombstone=tombstone,
        )
        bucket.append(record)
        return record

    def records(self, topic: str) -> list[StoredRecord]:
        out: list[StoredRecord] = []
        for partition in range(self.partitions(topic)):
            out.extend(self._topics[topic][partition])
        return out

    def partition_records(self, topic: str, partition: int) -> list[StoredRecord]:
        return list(self._topics[topic][partition])

    def fetch(
        self, topic: str, partition: int, offset: int, limit: int
    ) -> list[StoredRecord]:
        return self._topics[topic][partition][offset:offset + limit]

    def end_offset(self, topic: str, partition: int) -> int:
        return len(self._topics[topic][partition])

    def end_offsets(self, topic: str) -> dict[int, int]:
        return {
            partition: len(self._topics[topic][partition])
            for partition in range(self.partitions(topic))
        }

    def total_records(self, topic: str) -> int:
        return sum(self.end_offsets(topic).values())


@dataclass
class OutboxRow:
    row_id: int
    event_id: str
    topic: str
    key: str
    value: str
    attempts: int = 0
    published: bool = False
    last_error: str | None = None


def simulate_outbox_relay(
    log: EventLog,
    rows: list[OutboxRow],
    *,
    transient_failures: dict[int, int] | None = None,
    crash_after_ack_rows: set[int] | None = None,
    permanent_fail_rows: set[int] | None = None,
    batch_size: int = 50,
    max_attempts: int = 10,
    max_cycles: int = 60,
    topic_partitions: dict[str, int] | None = None,
) -> dict[str, Any]:
    """Simulate synchronous ack-gated outbox relay with retry and duplicates."""

    transient_remaining = dict(transient_failures or {})
    crash_rows = set(crash_after_ack_rows or set())
    permanent_rows = set(permanent_fail_rows or set())
    crashed_once: set[int] = set()
    partitions_by_topic = dict(topic_partitions or {})
    cycles = 0
    while cycles < max_cycles:
        due = [
            row
            for row in rows
            if not row.published and row.attempts < max_attempts
        ][:batch_size]
        if not due:
            break
        cycles += 1
        for row in due:
            row.attempts += 1
            try:
                if row.row_id in permanent_rows:
                    raise RuntimeError("simulated broker rejection")
                remaining = transient_remaining.get(row.row_id, 0)
                if remaining > 0:
                    transient_remaining[row.row_id] = remaining - 1
                    raise RuntimeError("simulated transient broker timeout")
                log.append(
                    row.topic,
                    row.key,
                    row.value,
                    headers={"eventId": row.event_id, "rowId": str(row.row_id)},
                    partitions=partitions_by_topic.get(row.topic, 1),
                )
                if row.row_id in crash_rows and row.row_id not in crashed_once:
                    crashed_once.add(row.row_id)
                    raise RuntimeError("simulated crash after broker ack before outbox mark")
                row.published = True
                row.last_error = None
            except RuntimeError as exc:
                row.last_error = str(exc)

    broker_records = sum(log.total_records(topic) for topic in log.topics())
    event_counts: dict[str, int] = {}
    for topic in log.topics():
        for record in log.records(topic):
            event_id = record.headers.get("eventId", "")
            event_counts[event_id] = event_counts.get(event_id, 0) + 1
    duplicate_events = sum(count - 1 for count in event_counts.values() if count > 1)
    dead_letter_rows = [
        row for row in rows if not row.published and row.attempts >= max_attempts
    ]
    pending_rows = [row for row in rows if not row.published]
    return {
        "rows_total": len(rows),
        "cycles": cycles,
        "published_rows": sum(1 for row in rows if row.published),
        "pending_rows": len(pending_rows),
        "dead_letter_rows": len(dead_letter_rows),
        "dead_letter_row_ids": [row.row_id for row in dead_letter_rows],
        "duplicate_events": duplicate_events,
        "broker_records": broker_records,
        "unique_published_events": len(event_counts),
        "total_attempts": sum(row.attempts for row in rows),
        "max_observed_attempts": max(row.attempts for row in rows) if rows else 0,
        "row_attempts": {row.row_id: row.attempts for row in rows},
        "row_published": {row.row_id: row.published for row in rows},
        "row_last_error": {
            row.row_id: row.last_error for row in rows if row.last_error
        },
    }


def total_lag(
    end_offsets: dict[int, int], committed: dict[int, int]
) -> int:
    return sum(
        end_offsets[partition] - committed.get(partition, 0)
        for partition in end_offsets
    )


def compact_snapshot(
    records: list[StoredRecord],
) -> dict[str, Any]:
    """Return latest-record-per-key view plus tombstone removal."""

    latest: dict[str, StoredRecord] = {}
    for record in sorted(records, key=lambda item: (item.partition, item.offset)):
        latest[record.key] = record
    compacted = [
        record
        for record in latest.values()
        if not record.tombstone
    ]
    compacted.sort(key=lambda item: (item.partition, item.offset))
    tombstones = sorted(
        key for key, record in latest.items() if record.tombstone
    )
    return {
        "compacted": compacted,
        "tombstones": tombstones,
        "latest_by_key": {
            key: record for key, record in latest.items() if not record.tombstone
        },
    }
