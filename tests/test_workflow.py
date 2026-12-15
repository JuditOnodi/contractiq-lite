import json
from unittest.mock import patch

import pytest

from src.duplicate_detection import check_for_duplicate
from src.output_validation import validate_llm_response
from src.risk_assessment import assess_contract
from src.main import process_contract


MOCK_FILE = "examples/llm_response.json"
VALID_CONTRACT = "examples/input_valid.docx"


def load_mock_extraction():
    with open(MOCK_FILE, encoding="utf-8") as file:
        return json.load(file)


def test_valid_llm_response():
    extraction = load_mock_extraction()
    result = validate_llm_response(extraction)

    assert result["supplier_name"]["value"] == "ABC Components B.V."


def test_malformed_json_is_rejected():
    with pytest.raises(ValueError, match="not valid JSON"):
        validate_llm_response("{invalid json")


def test_missing_required_field_is_rejected():
    extraction = load_mock_extraction()
    del extraction["supplier_name"]

    with pytest.raises(ValueError, match="Missing required field"):
        validate_llm_response(extraction)


def test_duplicate_contract_is_rejected():
    with pytest.raises(ValueError, match="Duplicate contract"):
        check_for_duplicate("abc123", ["abc123"])


def test_risk_assessment_calculates_shortfall():
    extraction = load_mock_extraction()
    extraction["payment_terms"]["value"] = 45

    result = assess_contract(extraction)

    assert result["terms"]["payment_terms"]["assessment"] == "Deviation"
    assert result["terms"]["payment_terms"]["shortfall"] == 15


def test_missing_supplier_prevents_airtable_delivery():
    extraction = load_mock_extraction()
    extraction["supplier_name"]["value"] = None
    extraction["supplier_name"]["extraction_status"] = "Missing"

    with patch(
        "src.main.find_existing_fingerprint",
        return_value=False
    ), patch(
        "src.main.extract_contract_information",
        return_value=extraction
    ), patch(
        "src.main.create_airtable_record"
    ) as airtable:

        with pytest.raises(ValueError, match="Supplier name is missing or unclear"):
            process_contract(VALID_CONTRACT, mock_mode=True)

        airtable.assert_not_called()