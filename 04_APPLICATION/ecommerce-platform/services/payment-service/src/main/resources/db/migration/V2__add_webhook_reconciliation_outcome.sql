-- Records the business reconciliation outcome for each accepted webhook event,
-- beyond simple provider+event_id deduplication.
ALTER TABLE webhook_events ADD COLUMN reconciliation_outcome VARCHAR(64);
