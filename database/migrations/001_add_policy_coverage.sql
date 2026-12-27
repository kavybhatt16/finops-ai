-- Migration 001: Add policy coverage and reporting rules
-- Applies to the original Day 3 development schema.
-- Backfill values are for our fictional development policy.

BEGIN;

ALTER TABLE policies
ADD COLUMN coverage_start_date DATE,
ADD COLUMN coverage_end_date DATE,
ADD COLUMN claim_reporting_days INTEGER;

UPDATE policies
SET coverage_start_date = '2026-01-01',
    coverage_end_date = '2026-12-31',
    claim_reporting_days = 30
WHERE policy_number = 'MOTOR-2026-001';

ALTER TABLE policies
ALTER COLUMN coverage_start_date SET NOT NULL,
ALTER COLUMN coverage_end_date SET NOT NULL,
ALTER COLUMN claim_reporting_days SET NOT NULL,

ADD CONSTRAINT valid_coverage_period
CHECK (coverage_end_date >= coverage_start_date),

ADD CONSTRAINT valid_reporting_days
CHECK (claim_reporting_days > 0);

COMMIT;