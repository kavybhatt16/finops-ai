
from modules.insurance_claims.claim_service import create_claim


def main():

    claim = create_claim(
        customer_name="Rahul Sharma",
        policy_number="MOTOR-2026-001",
        incident_description="Front bumper damaged in a road accident",
        incident_date="2026-12-05"
    )

    print("\nCLAIM SUCCESSFULLY CREATED")
    print("--------------------------")

    for key, value in claim.items():
        print(f"{key}: {value}")


if __name__ == "__main__":
    main()
