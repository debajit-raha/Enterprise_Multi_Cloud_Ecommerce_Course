"""Deterministic teaching simulation of ECS autoscaling policy decisions.

This module simulates the configured target-tracking CPU + ALB request step
policy on supplied metric samples. It is deterministic and offline: it does
not call Application Auto Scaling, ECS, CloudWatch or any cloud API, and it is
not a performance model of real AWS scaling behavior.
"""

from __future__ import annotations

from typing import Any, Mapping, Sequence


def simulate_autoscaling(
    policy: Mapping[str, Any],
    samples: Sequence[Mapping[str, Any]],
) -> dict[str, Any]:
    min_capacity = int(policy["min_capacity"])
    max_capacity = int(policy["max_capacity"])
    if min_capacity < 1 or max_capacity < min_capacity:
        raise ValueError("invalid autoscaling capacity bounds")
    cpu_target = float(policy["cpu_target"])
    cpu_scale_in_floor = float(policy["cpu_scale_in_floor"])
    alb_threshold = float(policy["alb_request_step_threshold"])
    step_out = int(policy["step_out_adjustment"])
    step_in = int(policy["step_in_adjustment"])
    out_cooldown_ms = int(policy["scale_out_cooldown_ms"])
    in_cooldown_ms = int(policy["scale_in_cooldown_ms"])
    if step_out < 1:
        raise ValueError("step_out_adjustment must be >= 1")
    if step_in >= 0:
        raise ValueError("step_in_adjustment must be negative")

    ordered = sorted(samples, key=lambda item: float(item["t"]))
    desired = min_capacity
    last_out_ms: int | None = None
    last_in_ms: int | None = None
    events: list[dict[str, Any]] = []
    series: list[dict[str, int]] = []

    for sample in ordered:
        t_ms = int(round(float(sample["t"]) * 1000.0))
        cpu = float(sample["cpu"])
        req_per_target = float(sample["req_per_target"])
        in_flight = int(sample["in_flight"])
        before = desired
        action = "none"
        reason = "within_target_band"

        high_load = cpu > cpu_target or req_per_target > alb_threshold
        low_load = cpu < cpu_scale_in_floor and req_per_target < alb_threshold

        if high_load:
            if desired >= max_capacity:
                reason = "at_max_capacity"
            elif last_out_ms is not None and (t_ms - last_out_ms) < out_cooldown_ms:
                reason = "scale_out_cooldown"
            elif req_per_target > alb_threshold:
                desired = min(max_capacity, desired + step_out)
                action = "scale_out_step"
                reason = "alb_request_threshold"
                last_out_ms = t_ms
            else:
                desired = min(max_capacity, desired + 1)
                action = "scale_out_cpu"
                reason = "cpu_above_target"
                last_out_ms = t_ms
        elif low_load:
            if desired <= min_capacity:
                reason = "at_min_capacity"
            elif in_flight > 0:
                reason = "scale_in_blocked_in_flight"
            elif last_in_ms is not None and (t_ms - last_in_ms) < in_cooldown_ms:
                reason = "scale_in_cooldown"
            else:
                desired = max(min_capacity, desired + step_in)
                action = "scale_in"
                reason = "low_load"
                last_in_ms = t_ms

        events.append(
            {
                "t_ms": t_ms,
                "cpu": cpu,
                "req_per_target": req_per_target,
                "in_flight": in_flight,
                "desired_before": before,
                "desired_after": desired,
                "action": action,
                "reason": reason,
            }
        )
        series.append({"t_ms": t_ms, "desired": desired})

    within_bounds = all(min_capacity <= point["desired"] <= max_capacity for point in series)
    return {
        "simulation_only": True,
        "aws_autoscaling_executed": "NOT EXECUTED",
        "description": (
            "Deterministic teaching simulation of CPU target tracking and ALB request "
            "step-scaling decisions; not an AWS capacity or scaling-time measurement."
        ),
        "policy": {
            "min_capacity": min_capacity,
            "max_capacity": max_capacity,
            "cpu_target": cpu_target,
            "cpu_scale_in_floor": cpu_scale_in_floor,
            "alb_request_step_threshold": alb_threshold,
            "step_out_adjustment": step_out,
            "step_in_adjustment": step_in,
            "scale_out_cooldown_ms": out_cooldown_ms,
            "scale_in_cooldown_ms": in_cooldown_ms,
        },
        "sample_count": len(events),
        "initial_desired": min_capacity,
        "final_desired": desired,
        "within_bounds": within_bounds,
        "scale_out_events": sum(1 for item in events if item["action"].startswith("scale_out")),
        "scale_in_events": sum(1 for item in events if item["action"] == "scale_in"),
        "blocked_scale_in_in_flight": sum(
            1 for item in events if item["reason"] == "scale_in_blocked_in_flight"
        ),
        "scale_out_cooldown_blocks": sum(
            1 for item in events if item["reason"] == "scale_out_cooldown"
        ),
        "scale_in_cooldown_blocks": sum(
            1 for item in events if item["reason"] == "scale_in_cooldown"
        ),
        "events": events,
        "desired_series": series,
    }
