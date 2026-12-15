def is_duplicate(contract_fingerprint, existing_fingerprints):
    """
    Check whether a contract fingerprint already exists.

    Returns True if the fingerprint is already recorded.
    Returns False if it is new.
    """
    if not contract_fingerprint:
        raise ValueError("Contract fingerprint is required.")

    return contract_fingerprint in existing_fingerprints


def check_for_duplicate(contract_fingerprint, existing_fingerprints):
    """
    Stop processing if the contract has already been recorded.
    """
    if is_duplicate(contract_fingerprint, existing_fingerprints):
        raise ValueError(
            "Duplicate contract — no new record created."
        )

    return True