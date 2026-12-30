from enum import Enum


class ClaimStatus(str, Enum):

    SUBMITTED = "SUBMITTED"
    UNDER_REVIEW = "UNDER_REVIEW"
    NEEDS_INFO = "NEEDS_INFO"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"


ALLOWED_TRANSITIONS = {
    ClaimStatus.SUBMITTED: {
        ClaimStatus.UNDER_REVIEW
    },

    ClaimStatus.UNDER_REVIEW: {
        ClaimStatus.APPROVED,
        ClaimStatus.REJECTED,
        ClaimStatus.NEEDS_INFO
    },

    ClaimStatus.NEEDS_INFO: {
        ClaimStatus.UNDER_REVIEW
    },

    ClaimStatus.APPROVED: set(),

    ClaimStatus.REJECTED: set()
}


def validate_transition(
    current_status: str,
    new_status: str
) -> None:

    current = ClaimStatus(current_status)
    target = ClaimStatus(new_status)

    if target not in ALLOWED_TRANSITIONS[current]:
        raise ValueError(
            f"Invalid status transition: "
            f"{current.value} to {target.value}"
        )