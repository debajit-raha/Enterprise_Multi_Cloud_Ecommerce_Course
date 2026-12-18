"""Release/deployment report gate, workflow audit and promotion/deploy helpers.

Reference 56. All validation is local/offline; cloud deployment and rollback
commands are approval-gated and NOT EXECUTED by local validation.
"""

__all__ = ["gate", "workflow_audit"]
