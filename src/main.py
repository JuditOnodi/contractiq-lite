
import argparse
import json
from datetime import datetime, timezone

from src.input_validation import validate_contract
from src.duplicate_detection import check_for_duplicate
from src.openai_client import extract_contract_information
from src.output_validation import validate_llm_response
from src.risk_assessment import assess_contract
from src.airtable_client import (
    find_existing_fingerprint,
    create_airtable_record,
)


def prepare_airtable_record(contract, assessment):
    """Convert the validated assessment into the Airtable field structure."""

    terms = assessment["terms"]

    return {
        "Supplier Name": assessment["supplier_name"],
        "Contract File Name": contract["file_name"],

        "Payment Terms": terms["payment_terms"]["actual_value"],
        "Payment Evidence": terms["payment_terms"]["evidence"],
        "Payment Clause": terms["payment_terms"]["clause_reference"],
        "Payment Assessment": terms["payment_terms"]["assessment"],

        "Price Increase Notice": terms["price_increase_notification"]["actual_value"],
        "Price Increase Evidence": terms["price_increase_notification"]["evidence"],
        "Price Increase Clause": terms["price_increase_notification"]["clause_reference"],
        "Price Increase Assessment": terms["price_increase_notification"]["assessment"],

        "Warranty": terms["warranty"]["actual_value"],
        "Warranty Evidence": terms["warranty"]["evidence"],
        "Warranty Clause": terms["warranty"]["clause_reference"],
        "Warranty Assessment": terms["warranty"]["assessment"],

        "Termination Notice": terms["termination_notice"]["actual_value"],
        "Termination Evidence": terms["termination_notice"]["evidence"],
        "Termination Clause": terms["termination_notice"]["clause_reference"],
        "Termination Assessment": terms["termination_notice"]["assessment"],

        "Overall Status": assessment["overall_status"],
        "Contract Fingerprint": contract["contract_fingerprint"],
        "Processed At": datetime.now(timezone.utc).isoformat(),
    }


def process_contract(file_path, mock_mode=True):
    """
    Run the complete contract assessment workflow.

    Mock mode is enabled by default to avoid external API requests.
    """

    # 1. Validate the input file and extract its text
    contract = validate_contract(file_path)

    # 2. Check whether the contract already exists
    duplicate = find_existing_fingerprint(
        contract["contract_fingerprint"],
        mock_mode=mock_mode,
    )

    if duplicate:
        raise ValueError("Duplicate contract — no new record created.")

    # 3. Run the duplicate protection check
    check_for_duplicate(
        contract["contract_fingerprint"],
        [],
    )

    # 4. Extract contract information using the LLM client
    extraction = extract_contract_information(
        contract["contract_text"],
        contract["file_name"],
        mock_mode=mock_mode,
    )

    # 5. Validate the LLM response
    extraction = validate_llm_response(extraction)

    # 6. Stop if the supplier name is missing or unclear
    supplier = extraction["supplier_name"]

    if (
        supplier["extraction_status"] != "Found"
        or not supplier["value"]
        or not supplier["value"].strip()
    ):
        raise ValueError(
            "Supplier name is missing or unclear. "
            "No Airtable record was created."
        )

    # 7. Assess the commercial terms using Python
    assessment = assess_contract(extraction)

    # 8. Prepare the Airtable record
    record = prepare_airtable_record(contract, assessment)

    # 9. Send the record to Airtable (mock mode by default)
    delivery = create_airtable_record(
        record,
        mock_mode=mock_mode,
    )

    return {
        "success": True,
        "mock": mock_mode,
        "supplier_name": assessment["supplier_name"],
        "overall_status": assessment["overall_status"],
        "delivery": delivery,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="ContractIQ Lite - Supplier Contract Risk Extractor"
    )

    parser.add_argument(
        "file",
        help="Path to a .docx or digitally readable .pdf contract",
    )

    args = parser.parse_args()

    result = process_contract(args.file, mock_mode=True)

    print(json.dumps(result, indent=2, ensure_ascii=False))
