
import argparse
import json
import requests
from pathlib import Path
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


def process_contract(
    file_path,
    llm_mock_mode=True,
    airtable_mock_mode=True,
):
    """
    Run the complete contract assessment workflow.

    OpenAI extraction and Airtable delivery have separate mock settings.
    """

    # 1. Validate input and extract contract text
    contract = validate_contract(file_path)

    # 2. Check whether the contract already exists.
    # Duplicate lookup remains in mock mode when Airtable is mocked.
    duplicate = find_existing_fingerprint(
        contract["contract_fingerprint"],
        mock_mode=airtable_mock_mode,
    )

    if duplicate:
        raise ValueError("Duplicate contract — no new record created.")

    # 3. Run local duplicate protection check
    check_for_duplicate(
        contract["contract_fingerprint"],
        [],
    )

    # 4. Extract contract information using OpenAI
    extraction = extract_contract_information(
        contract["contract_text"],
        contract["file_name"],
        mock_mode=llm_mock_mode,
    )

    # 5. Validate the LLM response and verify evidence against source text
    extraction = validate_llm_response(
        extraction,
        contract["contract_text"],
    )

    # 6. Stop if supplier name is missing or unclear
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

    # 7. Assess commercial terms using Python
    assessment = assess_contract(extraction)

    # 8. Prepare the Airtable record
    record = prepare_airtable_record(contract, assessment)

    # 9. Send record to Airtable (mock mode for this demonstration)
    try:
        delivery = create_airtable_record(
            record,
            mock_mode=airtable_mock_mode,
        )

        return {
            "success": True,
            "mock": llm_mock_mode and airtable_mock_mode,
            "llm_mock": llm_mock_mode,
            "airtable_mock": airtable_mock_mode,
            "supplier_name": assessment["supplier_name"],
            "overall_status": assessment["overall_status"],
            "delivery": delivery,
        }

    except requests.RequestException as error:
        # Save the validated record locally if Airtable is unavailable
        fallback_file = (
            Path(__file__).resolve().parent.parent
            / "examples"
            / "pending_airtable_record.json"
        )

        with open(fallback_file, "w", encoding="utf-8") as file:
            json.dump(record, file, indent=2, ensure_ascii=False)

        return {
            "success": False,
            "mock": False,
            "llm_mock": llm_mock_mode,
            "airtable_mock": airtable_mock_mode,
            "supplier_name": assessment["supplier_name"],
            "overall_status": assessment["overall_status"],
            "delivery": {
                "success": False,
                "status": "Pending",
                "message": (
                    "Airtable delivery failed. "
                    "Record saved locally for retry."
                ),
                "error": str(error),
                "fallback_file": str(fallback_file),
            },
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

    result = process_contract(
        args.file,
        llm_mock_mode=False,
        airtable_mock_mode=True,
    )

    print(json.dumps(result, indent=2, ensure_ascii=False))
