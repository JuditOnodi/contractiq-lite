
import json


EXPECTED_UNITS = {
    "payment_terms": "days",
    "price_increase_notification": "days",
    "warranty": "months",
    "termination_notice": "days",
}

TERM_FIELDS = list(EXPECTED_UNITS.keys())

VALID_STATUSES = {"Found", "Missing", "Ambiguous"}


def validate_llm_response(response, contract_text=None):
    """
    Validate the structure and basic data types of an LLM response.
    Optionally verify that evidence quotes appear in the original contract.
    Accepts either a JSON string or a Python dictionary.
    """

    if isinstance(response, str):
        try:
            response = json.loads(response)
        except json.JSONDecodeError as error:
            raise ValueError("LLM response is not valid JSON.") from error

    if not isinstance(response, dict):
        raise ValueError("LLM response must be a JSON object.")

    required_fields = ["supplier_name"] + TERM_FIELDS

    for field in required_fields:
        if field not in response:
            raise ValueError(f"Missing required field: {field}")

    # Validate supplier name
    supplier = response["supplier_name"]

    if not isinstance(supplier, dict):
        raise ValueError("Supplier name must be an object.")

    if "value" not in supplier or "extraction_status" not in supplier:
        raise ValueError("Supplier name is missing required fields.")

    if supplier["value"] is not None and not isinstance(supplier["value"], str):
        raise ValueError("Supplier name must be text or null.")

    if supplier["extraction_status"] not in VALID_STATUSES:
        raise ValueError("Invalid supplier extraction status.")

    if supplier["extraction_status"] == "Found":
        if not supplier["value"] or not supplier["value"].strip():
            raise ValueError("Supplier name cannot be empty when status is Found.")

    # Validate the four commercial terms
    for field in TERM_FIELDS:
        term = response[field]

        if not isinstance(term, dict):
            raise ValueError(f"{field} must be an object.")

        required_term_fields = [
            "value",
            "unit",
            "evidence",
            "clause_reference",
            "extraction_status",
        ]

        for required_field in required_term_fields:
            if required_field not in term:
                raise ValueError(
                    f"{field} is missing required field: {required_field}"
                )

        if term["unit"] != EXPECTED_UNITS[field]:
            raise ValueError(f"Invalid unit for {field}.")

        if term["extraction_status"] not in VALID_STATUSES:
            raise ValueError(f"Invalid extraction status for {field}.")

        value = term["value"]

        if value is not None:
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                raise ValueError(f"{field} value must be numeric or null.")

            if value < 0:
                raise ValueError(f"{field} value cannot be negative.")

        if not isinstance(term["evidence"], str):
            raise ValueError(f"{field} evidence must be text.")

        if not isinstance(term["clause_reference"], str):
            raise ValueError(f"{field} clause reference must be text.")

        if term["extraction_status"] == "Found":
            if value is None:
                raise ValueError(
                    f"{field} must have a value when status is Found."
                )

            if not term["evidence"].strip():
                raise ValueError(
                    f"{field} must have evidence when status is Found."
                )

            # Verify the evidence quote against the original contract.
            if contract_text is not None:
                if term["evidence"].strip() not in contract_text:
                    term["extraction_status"] = "Ambiguous"

    return response
