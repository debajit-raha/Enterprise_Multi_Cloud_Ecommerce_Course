ALTER TABLE invoices
    ADD COLUMN owner_ref VARCHAR(128) NOT NULL DEFAULT 'unassigned';

ALTER TABLE invoices
    ALTER COLUMN owner_ref DROP DEFAULT;
