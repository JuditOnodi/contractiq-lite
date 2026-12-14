# ContractIQ Lite – AI Supplier Contract Risk Extractor

## Project overview

ContractIQ Lite is an AI-powered prototype that extracts and assesses key commercial terms from supplier contracts. It uses an LLM to identify contractual information and Python to validate the extracted data and compare it against predefined company standards.

The objective is to help procurement teams identify potential commercial deviations and clauses requiring further review.

## Scope

The prototype processes one supplier contract per run.

It extracts four commercial terms:

| Commercial term | Company standard |
|---|---:|
| Payment terms | Minimum 60 days |
| Price increase notification | Minimum 90 days |
| Warranty | Minimum 24 months |
| Termination notice | Minimum 90 days |

For each term, the system captures the normalized value, exact contractual wording, clause reference where available, and assessment.

The system uses three assessment statuses:

- **Compliant:** Meets or exceeds the company standard.
- **Deviation:** Falls below the company standard.
- **Needs review:** Missing, ambiguous or unreliable contractual information.

The overall assessment is **Needs review** if any term requires review; otherwise, it is **Deviation** if any term falls below the standard; otherwise, it is **Compliant**.

## System workflow

1. The user uploads one Word (`.docx`) or digitally readable PDF contract.
2. Python validates the file and calculates its SHA-1 fingerprint to identify duplicates.
3. Contract text is sent to the OpenAI API for structured extraction.
4. The LLM returns the supplier name and four commercial terms as JSON, including contractual evidence and clause references.
5. Python validates the extracted data and compares the values against company standards.
6. The validated assessment is sent to Airtable through its Web API.
7. If Airtable is unavailable, the validated result is saved locally as JSON for later retry.

A record is not created if the supplier name is missing or unclear. Duplicate contracts are not processed again.

## Technology stack

- **Python:** Main processing and integration logic.
- **OpenAI API:** Contract information extraction.
- **JSON:** Structured data exchange.
- **Airtable Web API:** Destination system for contract assessments.
- **python-docx / PyMuPDF:** Document text extraction.
- **Requests:** API communication.
- **GitHub:** Version control and project documentation.

## Repository structure

```text
contractiq-lite/
│
├── README.md
├── agents.md
├── contracts.md
├── .gitignore
│
├── src/
├── examples/
├── tests/
│
├── requirements.txt
└── .env.example
```

The folders and files for implementation, examples and tests will be added as development progresses.

## Configuration and security

API credentials must be stored in environment variables and must never be committed to GitHub.

Contract documents are treated as untrusted input. Only relevant contract text is sent to the LLM, and only validated assessment results are sent to Airtable.

## Project limitations

ContractIQ Lite is an educational prototype, not a production SaaS application or a legal advice tool.

Its assessments are based on predefined commercial standards. Any contractual deviation or item marked "Needs review" requires human review.

## Project status

Prototype development in progress.
