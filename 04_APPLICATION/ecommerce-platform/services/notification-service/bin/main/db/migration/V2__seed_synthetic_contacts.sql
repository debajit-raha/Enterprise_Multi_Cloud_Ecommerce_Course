INSERT INTO notification_contacts (customer_ref, email, display_name, enabled, updated_at)
VALUES
    ('cust_synthetic_001', 'customer-001@example.invalid', 'Synthetic Customer One', TRUE,
     TIMESTAMPTZ '2026-12-01T00:00:00Z'),
    ('cust_synthetic_002', 'customer-002@example.invalid', 'Synthetic Customer Two', TRUE,
     TIMESTAMPTZ '2026-12-01T00:00:00Z'),
    ('cust_synthetic_disabled', 'disabled-001@example.invalid', 'Synthetic Disabled', FALSE,
     TIMESTAMPTZ '2026-12-01T00:00:00Z'),
    ('cust_synthetic_bounce', 'bounce-001@example.invalid', 'Synthetic Bounce', TRUE,
     TIMESTAMPTZ '2026-12-01T00:00:00Z')
ON CONFLICT (customer_ref) DO NOTHING;
