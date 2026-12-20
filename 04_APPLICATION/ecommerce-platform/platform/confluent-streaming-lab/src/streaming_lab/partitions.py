"""Deterministic Kafka-style partitioning and consumer group assignment.

The partitioner implements the murmur2 hash used by the Java Kafka client's
default partitioner so the local simulator is stable across Python runs. It is
not broker-verified and makes no claim of matching every custom partitioner.
"""

from __future__ import annotations

from typing import Iterable, Sequence


def murmur2(data: bytes) -> int:
    """Return the signed 32-bit Kafka murmur2 hash for a byte string."""

    length = len(data)
    seed = 0x9747B28C
    m = 0x5BD1E995
    r = 24
    h = (seed ^ length) & 0xFFFFFFFF
    length4 = length // 4
    for index in range(length4):
        offset = index * 4
        k = (
            data[offset]
            | (data[offset + 1] << 8)
            | (data[offset + 2] << 16)
            | (data[offset + 3] << 24)
        )
        k = (k * m) & 0xFFFFFFFF
        k ^= k >> r
        k = (k * m) & 0xFFFFFFFF
        h = (h * m) & 0xFFFFFFFF
        h ^= k
    remainder = length % 4
    if remainder >= 3:
        h ^= data[length4 * 4 + 2] << 16
    if remainder >= 2:
        h ^= data[length4 * 4 + 1] << 8
    if remainder >= 1:
        h ^= data[length4 * 4]
        h = (h * m) & 0xFFFFFFFF
    h ^= h >> 13
    h = (h * m) & 0xFFFFFFFF
    h ^= h >> 15
    return h if h < 0x80000000 else h - 0x100000000


def partition_for(key: str, partitions: int) -> int:
    """Return a deterministic partition in [0, partitions) for a string key."""

    if partitions <= 0:
        raise ValueError("partitions must be positive")
    if key is None:
        raise ValueError("key must not be None for keyed repository records")
    hashed = murmur2(key.encode("utf-8"))
    return (hashed & 0x7FFFFFFF) % partitions


def assign_range(
    partitions: Iterable[int], members: Sequence[str]
) -> dict[str, list[int]]:
    """Kafka RangeAssignor-style deterministic assignment."""

    if not members:
        return {}
    ordered_partitions = sorted(partitions)
    ordered_members = sorted(members)
    assignment: dict[str, list[int]] = {member: [] for member in ordered_members}
    member_count = len(ordered_members)
    base = len(ordered_partitions) // member_count
    extra = len(ordered_partitions) % member_count
    cursor = 0
    for index, member in enumerate(ordered_members):
        count = base + (1 if index < extra else 0)
        assignment[member] = ordered_partitions[cursor:cursor + count]
        cursor += count
    return assignment


def assignment_summary(assignment: dict[str, list[int]]) -> dict[str, int]:
    return {member: len(parts) for member, parts in assignment.items()}


def verify_assignment(
    assignment: dict[str, list[int]], expected_partition_count: int
) -> list[str]:
    errors: list[str] = []
    seen: list[int] = []
    for member, parts in assignment.items():
        for part in parts:
            if part < 0 or part >= expected_partition_count:
                errors.append(f"{member}: partition {part} out of range")
            seen.append(part)
    if sorted(seen) != list(range(expected_partition_count)):
        errors.append(
            f"assignment does not cover all partitions exactly once: {sorted(seen)}"
        )
    sizes = [len(parts) for parts in assignment.values()]
    if sizes and max(sizes) - min(sizes) > 1:
        errors.append(f"assignment imbalanced: sizes={sizes}")
    return errors
