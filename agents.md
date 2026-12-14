# ContractIQ Lite — Agent Instructions

## 1. Project Purpose

ContractIQ Lite is a small AI-powered procurement prototype that extracts and assesses key commercial terms and potential deviations from supplier contracts.

The application helps procurement professionals identify important contractual terms more consistently and efficiently.

It is a learning prototype for the Ironhack System Contracts and AI Integration project. It is not a production SaaS application and does not provide legal advice.

## 2. Active Scope

The application processes one supplier contract per run.

Accepted input formats:
- Word documents (`.docx`)
- Digitally readable PDF documents (`.pdf`)

Scanned PDFs and OCR are excluded.

The application extracts the following four commercial terms:

| Commercial term | Company standard |
|---|---:|
| Payment terms | Minimum 60 days |
| Price increase notification | Minimum 90 days |
| Warranty | Minimum 24 months |
| Termination notice | Minimum 90 days |

The supplier name must be extracted from the contract itself.

The application must capture:
- Normalised extracted value
- Exact contractual wording
- Section or clause reference, where available
- Assessment status

The final validated assessment is sent to Airtable.

## 3. System Architecture

The integration follows this workflow:

1. User supplies one contract document.
2. Python validates the input file.
3. Python calculates a SHA-1 fingerprint.
4. Python checks Airtable for an existing fingerprint.
5. Python extracts readable contract text.
6. OpenAI API performs the contractual information extraction.
7. Python validates the LLM response.
8. Python compares extracted values against company standards.
9. Python calculates any numerical shortfalls.
10. Python sends the validated assessment to Airtable.
11. Python saves a local JSON result if Airtable delivery fails.

System responsibilities:

- Input system: Local Word/PDF document.
- LLM: OpenAI API.
- Processing and validation: Python.
- Destination system: Airtable via Airtable Web API.

The LLM must only perform language extraction. It must not calculate deviations or determine numerical compliance.

## 4. Assessment Rules

Each commercial term must receive exactly one of these statuses:

- `Compliant`: Meets or exceeds the company standard.
- `Deviation`: Falls below the company standard.
- `Needs review`: Missing, ambiguous or not reliably extractable.

Python performs all numerical comparisons.

Example:
- Payment terms extracted: 45 days.
- Company standard: 60 days.
- Assessment: Deviation.
- Shortfall: 15 days.

Overall status priority:

1. `Needs review` if any commercial term needs review.
2. Otherwise, `Deviation` if at least one term is below standard.
3. Otherwise, `Compliant`.

Missing or ambiguous information must never be treated as compliant.

## 5. Supplier Name Rules

The supplier name must be extracted from the contract.

If the supplier name is missing or unclear:
- Stop processing before Airtable record creation.
- Do not guess or invent a supplier name.
- Report a clear error to the user.

If the supplier name is clear but one or more commercial terms are missing or ambiguous:
- Retain the extracted information.
- Mark affected terms as `Needs review`.
- Create the Airtable record.

## 6. Input Contract

Source: Local document upload.

Accepted formats:
- `.docx`
- Digitally readable `.pdf`

Requirements:
- One contract per run.
- File must not be empty.
- File must be readable.
- Supplier name must be identifiable before Airtable delivery.

Reject:
- Unsupported file formats.
- Empty files.
- Unreadable documents.
- Scanned PDFs requiring OCR.

## 7. LLM Contract

The LLM receives:
- Extracted contract text.
- The defined extraction instructions.

The LLM must return structured JSON containing:

- Supplier name.
- Payment terms.
- Price increase notification period.
- Warranty period.
- Termination notice period.

For each commercial term, return:
- Normalised value.
- Exact contractual evidence.
- Clause or section reference, if available.
- Extraction status: found, missing or ambiguous.

Normalised units:
- Payment terms: days.
- Price increase notification: days.
- Warranty: months.
- Termination notice: days.

LLM restrictions:
- Never invent missing information.
- Never invent evidence or clause references.
- Preserve contractual meaning and conditions.
- Return missing or ambiguous information explicitly.
- Return JSON only.
- Do not determine compliance.
- Do not calculate numerical deviations.

## 8. Output Contract

Destination: Airtable.

Base: `ContractIQ Lite`

Table: `Contract Assessments`

One record represents one contract.

Required fields:

- Supplier Name
- Contract File Name
- Payment Terms
- Payment Evidence
- Payment Clause
- Payment Assessment
- Price Increase Notice
- Price Increase Evidence
- Price Increase Clause
- Price Increase Assessment
- Warranty
- Warranty Evidence
- Warranty Clause
- Warranty Assessment
- Termination Notice
- Termination Evidence
- Termination Clause
- Termination Assessment
- Overall Status
- Contract Fingerprint
- Processed At

Allowed assessment values:
- Compliant
- Deviation
- Needs review

The output must be validated before Airtable delivery.

## 9. Duplicate Protection

Use SHA-1 to generate a fingerprint from the contract file contents.

Store the fingerprint in Airtable.

Before creating a new record:
- Check whether the fingerprint already exists.
- If it exists, stop processing.
- Report: `Duplicate contract — no new record created.`

SHA-1 is used only for basic duplicate detection, not security-sensitive integrity verification.

## 10. Error Handling and Reliability

The application must handle:

1. Missing or invalid input file.
2. Unsupported or unreadable file format.
3. Missing or unclear supplier name.
4. Invalid JSON returned by the LLM.
5. Missing required LLM output fields.
6. Invalid data types or values.
7. Duplicate contract.
8. Airtable API failure.

Errors must be clear and understandable.

If Airtable is unavailable:
- Save the validated result locally as JSON.
- Report that Airtable delivery failed.
- Allow a later retry.
- Never report successful delivery without Airtable confirmation.

## 11. Repository Map

Expected project structure:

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
│   ├── input_validation.py
│   ├── document_reader.py
│   ├── llm_transform.py
│   ├── output_validation.py
│   ├── risk_assessment.py
│   ├── airtable_client.py
│   └── integration.py
│
├── examples/
│   ├── input_valid
│   ├── input_invalid
│   ├── llm_response.json
│   └── output_record.json
│
├── tests/
│
└── output/
```

This is the intended structure. Keep the implementation simple and avoid unnecessary files or modules.

## 12. Development and Testing Commands

Use Python and a virtual environment.

Expected commands:

```bash
python -m venv .venv
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Run the application:

```bash
python -m src.integration
```

Run tests:

```bash
pytest
```

Adjust commands only when the implemented entry point requires it, and document the final commands in README.md.

## 13. API Credentials and Security

Never hardcode API keys or credentials.

Use environment variables for:
- OpenAI API key.
- Airtable API token.
- Airtable base ID.
- Airtable table configuration, if required.

Use `.env` for local secrets.

Never commit `.env` or credentials to GitHub.

Provide `.env.example` containing variable names and placeholder values only.

Do not ask the user to paste API keys into ChatGPT.

Default to mock/offline testing.

Before any potentially paid OpenAI API request:
- Explain why the live request is needed.
- Explain the mock/offline alternative.
- Explain possible costs.
- Obtain the user's explicit approval.

## 14. File Change Rules

- Follow this document as the project instruction source.
- Work only within the approved project scope.
- Keep code beginner-friendly and understandable.
- Implement one logical component at a time.
- Do not change agreed system contracts without user approval.
- Do not overwrite working files unnecessarily.
- Do not introduce additional dependencies without a clear reason.
- Test changes before considering them complete.
- Never commit secrets or confidential supplier information.

## 15. Definition of Done

The project is complete when:

- A valid Word/PDF contract can be processed.
- Input validation works.
- The LLM extracts the four commercial terms.
- Exact contractual evidence and clause references are captured.
- LLM output is validated.
- Python calculates numerical deviations correctly.
- Overall status is assigned correctly.
- Duplicate contracts are detected.
- Valid results are sent to Airtable or safely mocked.
- Airtable failures are handled.
- At least four failure scenarios are tested and documented.
- README.md and contracts.md are complete.
- Valid and invalid input examples are included.
- A generated LLM result is included.
- Destination result or safe mock evidence is included.
- Dependency information is documented.
- Environment variable names are documented without secrets.
- GitHub repository contains the required deliverables.

## 16. Explicitly Out of Scope

Do not implement:

- Autonomous AI agents.
- MCP.
- RAG.
- Multi-tenancy.
- User login or authentication.
- Subscription or billing functionality.
- Contract portfolio benchmarking.
- Full dashboard or analytics platform.
- OCR for scanned documents.
- Automatic legal approval.
- Legal advice.
- Production SaaS infrastructure.
- Additional integrations beyond the agreed input, LLM and Airtable workflow.

## Final Instruction

ContractIQ Lite is a limited-scope educational prototype.

Prioritise a working, tested and documented integration over additional features.

Do not expand the project without the user's explicit approval.
