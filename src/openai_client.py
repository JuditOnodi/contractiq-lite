import json
import os
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

from src.llm_transform import build_extraction_prompt


# Load environment variables from the project .env file
load_dotenv()


def extract_contract_information(
    contract_text,
    file_name,
    mock_mode=True,
):
    """
    Extract supplier and commercial terms from a contract.

    Mock mode uses a saved JSON response and makes no API call.
    Live mode sends the contract text to OpenAI.
    """

    if not contract_text or not contract_text.strip():
        raise ValueError("Contract text is required.")

    if not file_name or not file_name.strip():
        raise ValueError("Contract file name is required.")

    # MOCK MODE: use the saved example response
    if mock_mode:
        mock_file = (
            Path(__file__).resolve().parent.parent
            / "examples"
            / "llm_response.json"
        )

        if not mock_file.exists():
            raise FileNotFoundError(
                "Mock LLM response file was not found."
            )

        with open(mock_file, "r", encoding="utf-8") as file:
            return json.load(file)

    # LIVE MODE: call OpenAI
    api_key = os.getenv("OPENAI_API_KEY")

    if not api_key:
        raise ValueError("OPENAI_API_KEY is not configured.")

    client = OpenAI(api_key=api_key)

    messages = build_extraction_prompt(
        contract_text,
        file_name,
    )

    response = client.chat.completions.create(
        model=os.getenv("OPENAI_MODEL", "gpt-4o"),
        messages=messages,
        response_format={"type": "json_object"},
    )

    return json.loads(response.choices[0].message.content)