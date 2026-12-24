
CREATE TABLE policies (
    policy_number VARCHAR(50) PRIMARY KEY,
    customer_name VARCHAR(100) NOT NULL,
    policy_type VARCHAR(50) NOT NULL,
    is_active BOOLEAN NOT NULL DEFAULT TRUE
);

CREATE TABLE claims (
    claim_id UUID PRIMARY KEY,
    customer_name VARCHAR(100) NOT NULL,
    policy_number VARCHAR(50) NOT NULL,
    incident_description TEXT NOT NULL,
    incident_date DATE NOT NULL,
    status VARCHAR(30) NOT NULL DEFAULT 'SUBMITTED',
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_claim_policy
        FOREIGN KEY (policy_number)
        REFERENCES policies(policy_number)
);
