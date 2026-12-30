BEGIN;

ALTER TABLE claims
ADD CONSTRAINT valid_claim_status
CHECK (
    status IN (
        'SUBMITTED',
        'UNDER_REVIEW',
        'NEEDS_INFO',
        'APPROVED',
        'REJECTED'
    )
);

CREATE TABLE claim_audit_logs (
    audit_id UUID PRIMARY KEY,

    claim_id UUID NOT NULL,

    previous_status VARCHAR(30),

    new_status VARCHAR(30) NOT NULL,

    performed_by VARCHAR(100) NOT NULL,

    reason TEXT NOT NULL,

    request_id UUID NOT NULL,

    created_at TIMESTAMPTZ NOT NULL
        DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_audit_claim
        FOREIGN KEY (claim_id)
        REFERENCES claims(claim_id)
        ON DELETE RESTRICT
);

CREATE INDEX idx_audit_claim_history
ON claim_audit_logs (claim_id, created_at);

COMMIT;