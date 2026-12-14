# ContractIQ Lite — System Contracts

## 1. Purpose

This document defines the data contracts between the three main components of ContractIQ Lite:

1. Input: Supplier contract document.
2. LLM: OpenAI API for contractual information extraction.
3. Output: Airtable via Airtable Web API.

The purpose is to ensure that each component receives and produces predictable, validated data.

---

## 2. Input Contract — Supplier Contract Document

**Source system:** Local document upload.

**Accepted formats:**
- Microsoft Word (`.docx`)
- Digitally readable PDF (`.pdf`)

**Processing rules:**
- One contract per run.
- The supplier name must be extracted from the contract.
- The original filename is retained for traceability when available.
- The document must contain readable text.
- Empty, unreadable and unsupported files are rejected.
- Scanned PDFs requiring OCR are rejected.
- Missing contractual clauses do not cause the entire document to be rejected; they are handled during extraction.

**Fingerprint and duplicate protection:**

Python calculates a SHA-1 fingerprint from the original file contents.

Before calling the LLM, the application checks Airtable for an existing fingerprint.

If a matching fingerprint exists, processing stops and the user receives:

`Duplicate contract — no new record created.`

### Valid input example

A digitally readable PDF or `.docx` containing a supplier agreement, with identifiable contractual text.

### Invalid input examples

| Input | Expected result |
|---|---|
| Empty PDF | Reject |
| Scanned PDF without readable text | Reject |
| Unsupported `.xlsx` file | Reject |
| Unreadable Word document | Reject |
| Duplicate contract | Stop processing |

---

## 3. LLM Contract — Contractual Information Extraction

**LLM system:** OpenAI API.

**Input provided to the LLM:**
- Extracted contract text.
- Original filename, when available.
- Defined extraction instructions.

The LLM must extract the supplier name and four commercial terms.

### Required extraction fields

| Field | Normalised unit |
|---|---|
| Supplier name | Text |
| Payment terms | Days |
| Price increase notification | Days |
| Warranty | Months |
| Termination notice | Days |

### Required output for each commercial term

Each term must contain:

- `value`: Normalised numerical value, or null.
- `unit`: Expected unit.
- `evidence`: Exact contractual wording, or null.
- `clause_reference`: Section or clause reference, or null.
- `extraction_status`: Found, Missing or Ambiguous.

The supplier name must also have an extraction status: Found, Missing or Ambiguous.

### LLM response format

The LLM must return valid JSON using the following structure:

```json
{
  "supplier_name": "ABC Components B.V.",
  "supplier_name_status": "Found",
  "payment_terms": {
    "value": 60,
    "unit": "days",
    "evidence": "[Exact wording copied from the contract]",
    "clause_reference": "Annex 1, clause 7b",
    "extraction_status": "Found"
  },
  "price_increase_notification": {
    "value": 30,
    "unit": "days",
    "evidence": "[Exact wording copied from the contract]",
    "clause_reference": "Annex 1, clause 6b",
    "extraction_status": "Found"
  },
  "warranty": {
    "value": 30,
    "unit": "months",
    "evidence": "[Exact wording copied from the contract]",
    "clause_reference": "Annex 7, clause 1",
    "extraction_status": "Found"
  },
  "termination_notice": {
    "value": null,
    "unit": "days",
    "evidence": null,
    "clause_reference": null,
    "extraction_status": "Missing"
  }
}
```

*Note: The bracketed evidence strings are placeholders illustrating the required format, not actual contract quotations.*

### Extraction rules

- Do not invent contractual information.
- Do not invent clause references or evidence.
- Preserve the original meaning and any conditions attached to a term.
- Distinguish between missing and ambiguous information.
- Do not treat missing information as zero.
- Do not determine compliance.
- Do not calculate deviations.
- Return JSON only.

### Missing and ambiguous information

- `Found`: A reliable term has been identified.
- `Missing`: No relevant contractual provision has been identified.
- `Ambiguous`: Relevant wording exists, but the term cannot be reliably determined.

If the supplier name is missing or ambiguous, processing must stop before Airtable record creation.

If a commercial term is missing or ambiguous, the extraction result can still proceed to Python validation and assessment.

---

## 4. Python Validation and Risk Assessment Contract

Python is responsible for validating the LLM response and assessing the extracted values.

The LLM does not perform numerical comparisons.

### Company standards

| Commercial term | Minimum company standard |
|---|---:|
| Payment terms | 60 days |
| Price increase notification | 90 days |
| Warranty | 24 months |
| Termination notice | 90 days |

### Assessment rules

| Condition | Assessment |
|---|---|
| Extracted value meets or exceeds standard | Compliant |
| Extracted value is below standard | Deviation |
| Missing, ambiguous or unreliable extraction | Needs review |

Python calculates numerical shortfalls.

Example:

- Extracted payment terms: 45 days.
- Company standard: 60 days.
- Shortfall: 15 days.
- Assessment: Deviation.

### Overall status

The overall status is determined using this priority:

1. `Needs review` — at least one commercial term needs review.
2. `Deviation` — no terms need review, but at least one term falls below standard.
3. `Compliant` — all four terms meet or exceed their standards.

### Validation rules

Python must:
- Validate the JSON structure.
- Check required fields and data types.
- Check extraction status values.
- Validate numerical values and expected units.
- Ensure evidence and clause references are not invented or substituted.
- Reject invalid output before Airtable delivery.
- Prevent Airtable record creation if the supplier name is missing or unclear.

---

## 5. Output Contract — Airtable

**Destination system:** Airtable.

**Base:** `ContractIQ Lite`

**Table:** `Contract Assessments`

**API method:** HTTP POST to the Airtable Web API to create a record.

One Airtable record represents one supplier contract.

### Required Airtable fields

| Airtable field | Data type |
|---|---|
| Supplier Name | Text |
| Contract File Name | Text |
| Payment Terms | Number |
| Payment Evidence | Long text |
| Payment Clause | Text |
| Payment Assessment | Text |
| Price Increase Notice | Number |
| Price Increase Evidence | Long text |
| Price Increase Clause | Text |
| Price Increase Assessment | Text |
| Warranty | Number |
| Warranty Evidence | Long text |
| Warranty Clause | Text |
| Warranty Assessment | Text |
| Termination Notice | Number |
| Termination Evidence | Long text |
| Termination Clause | Text |
| Termination Assessment | Text |
| Overall Status | Text |
| Contract Fingerprint | Text |
| Processed At | Date and time |

### Allowed assessment values

- `Compliant`
- `Deviation`
- `Needs review`

### Output rules

- Only validated results may be sent to Airtable.
- Numerical assessments must be calculated by Python.
- Exact contractual evidence must be retained.
- Clause references must be retained when available.
- Missing or ambiguous terms must be recorded with `Needs review`.
- The contract fingerprint must be stored for duplicate detection.
- `Processed At` is generated automatically by Python as a timestamp when preparing the successful Airtable creation request. Successful processing is only confirmed after Airtable returns a successful response.

### Example output assessment

The synthetic test contract is expected to produce:

| Commercial term | Extracted value | Assessment |
|---|---:|---|
| Payment terms | 60 days | Compliant |
| Price increase notification | 30 days | Deviation |
| Warranty | 30 months | Compliant |
| Termination notice | Missing | Needs review |

**Expected overall status: Needs review.**

This is because the termination notice is missing, even though the price increase notification also falls below the company standard.

---

## 6. Failure Handling

| Failure scenario | Expected application behaviour |
|---|---|
| Missing or invalid input file | Reject and display an error |
| Unsupported or unreadable file | Reject before LLM processing |
| Missing or unclear supplier name | Stop; no Airtable record |
| Invalid JSON from LLM | Reject response |
| Missing required LLM output fields | Reject response |
| Invalid values or data types | Reject response |
| Duplicate contract fingerprint | Stop; no new record |
| Airtable API unavailable | Save validated JSON locally and report delivery failure |

The application must never report successful Airtable delivery unless Airtable confirms record creation.

If delivery fails, the validated JSON must be retained locally so it can be retried later.

---

## 7. Data Flow and Trust Boundaries

1. The user supplies a contract document.
2. Python validates the file and calculates its SHA-1 fingerprint.
3. Python checks Airtable for duplicates.
4. Python extracts readable text from the document.
5. The required contract text is sent to OpenAI for extraction.
6. Python validates the returned JSON.
7. Python assesses the four commercial terms against company standards.
8. Python sends the validated assessment to Airtable.
9. If Airtable delivery fails, Python saves the validated result locally as JSON.

### Trust boundaries

- Uploaded contract documents are treated as untrusted input.
- Only the necessary contract text is sent to the LLM.
- API credentials and unrelated information are never included in the LLM prompt.
- LLM output is not trusted until validated by Python.
- Only validated assessment data is sent to Airtable.
- API credentials are stored in environment variables.

---

## 8. Scope Limitations

This prototype processes one contract per run and assesses only the four defined commercial terms.

It does not provide legal advice or legal approval.

It does not implement OCR, autonomous agents, RAG, MCP, multi-tenancy, portfolio benchmarking, user authentication or billing.

The purpose is to demonstrate a reliable integration between a document input, an LLM transformation, deterministic Python validation and an API destination.
