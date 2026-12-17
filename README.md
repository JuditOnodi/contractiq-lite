
# ContractIQ Lite – AI Supplier Contract Risk Extractor

## 1. Project overview

ContractIQ Lite is an AI-powered prototype that extracts and assesses key commercial terms from supplier contracts.

It uses an LLM to identify contractual information and Python to validate the extracted data and compare it against predefined company standards.

The objective is to help procurement teams identify potential commercial deviations and clauses requiring further review.

## 2. Scope

The prototype processes one supplier contract per run.

It extracts four commercial terms:

| Commercial term | Company standard |
|---|---:|
| Payment terms | Minimum 60 days |
| Price increase notification | Minimum 90 days |
| Warranty | Minimum 24 months |
| Termination notice | Minimum 90 days |

For each term, the system captures:
- Normalized value
- Exact contractual wording
- Clause reference, where available
- Assessment and deviation

Assessment statuses:

- **Compliant:** Meets or exceeds the company standard.
- **Deviation:** Falls below the company standard.
- **Needs review:** Missing, ambiguous or unreliable contractual information.

Overall assessment priority:

1. Needs review
2. Deviation
3. Compliant

## 3. System architecture and workflow

1. User supplies one Word (`.docx`) or digitally readable PDF contract.
2. Python validates the file and calculates its SHA-1 fingerprint.
3. Duplicate detection checks whether the contract has already been processed.
4. Contract text is sent to the OpenAI API for structured extraction.
5. The LLM returns the supplier name and four commercial terms as JSON, including evidence and clause references.
6. Python validates the LLM response.
7. Python compares extracted values against company standards and calculates shortfalls.
8. The validated assessment is prepared for Airtable through its Web API.
9. If Airtable delivery fails, the validated result is saved locally as JSON for later retry.

A record is not created if the supplier name is missing or unclear.

## 4. Technology stack

| Technology | Purpose |
|---|---|
| Python | Main processing and integration logic |
| OpenAI API | Contract information extraction |
| JSON | Structured data exchange |
| Airtable Web API | Destination system |
| python-docx | Word document text extraction |
| PyMuPDF | PDF text extraction |
| Requests | API communication |
| python-dotenv | Environment configuration |
| pytest | Automated testing |
| GitHub | Version control and documentation |

## 5. Repository structure

```text
contractiq-lite/
│
├── README.md
├── agents.md
├── contracts.md
├── requirements.txt
├── .env.example
├── .gitignore
│
├── src/
│   ├── main.py
│   ├── input_validation.py
│   ├── duplicate_detection.py
│   ├── llm_transform.py
│   ├── openai_client.py
│   ├── output_validation.py
│   └── risk_assessment.py
│   └── airtable_client.py
│
├── examples/
│   ├── input_valid.docx
│   ├── input_valid.pdf
│   ├── input_invalid.txt
│   ├── llm_response.json
│   └── output_record.json
│
└── tests/
    └── test_workflow.py
```

## 6. Setup and configuration

### Requirements

- Python 3.13 or compatible version
- Git
- OpenAI API key for live LLM extraction
- Airtable personal access token, base ID and table name for live delivery

### Install dependencies

Clone the repository and enter its folder:

```bash
git clone https://github.com/JuditOnodi/contractiq-lite.git
cd contractiq-lite
```

Create and activate a virtual environment:

```bash
python -m venv .venv
source .venv/Scripts/activate
```

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

### Environment variables

Create a local `.env` file using `.env.example` as a template.

Configure these variables:

```text
OPENAI_API_KEY=
AIRTABLE_TOKEN=
AIRTABLE_BASE_ID=
AIRTABLE_TABLE_NAME=Contract Assessments
```

Never commit `.env` or expose API credentials.

## 7. Running the application

The current default workflow uses mock mode to avoid external API requests.

From the repository root, run:

```bash
python -m src.main examples/input_valid.docx
```

You can also use the digitally readable PDF example:

```bash
python -m src.main examples/input_valid.pdf
```

The application prints a structured JSON result containing the supplier name, extracted terms, evidence, assessments, fingerprint and delivery result.
**Live mode:** The current command-line workflow runs in mock mode. A genuine OpenAI extraction can be performed separately by calling the extraction function with `mock_mode=False` and a configured `OPENAI_API_KEY`. This does not enable live Airtable delivery.

## 8. Running automated tests

Run the test suite from the repository root:

```bash
python -m pytest -v
```

The current automated tests cover:
- Valid LLM response validation
- Malformed JSON rejection
- Missing required field rejection
- Duplicate contract rejection
- Numeric risk assessment and shortfall calculation
- Blocking Airtable delivery when the supplier name is missing

## 9. Error handling and reliability

The prototype includes handling for:
- Unsupported file formats
- Empty or unreadable documents
- Duplicate contracts
- Invalid or incomplete LLM responses
- Missing or unclear supplier names
- Airtable connection failures

If Airtable delivery fails, the validated record is saved locally in JSON format for later retry.

## 10. Security and trust boundaries

- Contract documents are treated as untrusted input.
- Instructions inside contract text must not override the extraction prompt.
- Only relevant contract text is sent to the LLM.
- Only validated assessment results are sent to Airtable.
- API credentials are stored in environment variables.
- SHA-1 is used for duplicate fingerprinting, not security-sensitive integrity verification.

## 11. Project limitations

ContractIQ Lite is an educational prototype, not a production SaaS application or a legal advice tool.

Its assessments are based on predefined commercial standards. Any contractual deviation or item marked "Needs review" requires human review.

The current end-to-end demonstration uses mock LLM and Airtable responses. Live API integration is implemented but has not yet been verified through live requests.

## 12. Project status

The ContractIQ Lite prototype implementation and automated testing are complete.

- The end-to-end contract assessment workflow has been successfully tested in mock mode.
- Six automated tests pass.
- One genuine OpenAI extraction was successfully performed using the synthetic supplier contract. The returned JSON was validated and assessed.
- The Airtable API client is implemented, but a live Airtable connection has not yet been tested. Destination delivery has been demonstrated using a safe mock response.
- Failure handling has been tested for invalid input, duplicate contracts, malformed JSON, missing required fields, missing supplier information and simulated Airtable connection failure.

**Current limitations:** This is a prototype, not a production-ready application. Live Airtable delivery, production deployment, authentication and multi-user functionality are outside the current scope.