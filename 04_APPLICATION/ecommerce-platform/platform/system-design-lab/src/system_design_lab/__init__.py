"""Reference 60 local system-design lab primitives and static review helpers.

Everything in this package is local/offline or 127.0.0.1 loopback only. No
cloud SDK, cloud credential, AWS API, throttling service deployment or broker
is used. Production and cloud actions remain NOT EXECUTED until separately
approved, evidenced and recorded.
"""

__all__ = [
    "autoscaling",
    "capacity",
    "lab_server",
    "primitives",
    "scenarios",
    "topology",
]
