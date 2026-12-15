
COMPANY_STANDARDS = {
    "payment_terms": {
        "minimum": 60,
        "unit": "days",
    },
    "price_increase_notification": {
        "minimum": 90,
        "unit": "days",
    },
    "warranty": {
        "minimum": 24,
        "unit": "months",
    },
    "termination_notice": {
        "minimum": 90,
        "unit": "days",
    },
}


def assess_contract(extraction):
    """
    Compare extracted contract terms against company standards.

    The LLM extracts information.
    Python performs all numeric comparisons.
    """

    results = {}

    for field, standard in COMPANY_STANDARDS.items():
        term = extraction[field]

        actual_value = term["value"]
        minimum_value = standard["minimum"]

        if term["extraction_status"] != "Found" or actual_value is None:
            status = "Needs review"
            shortfall = None

        elif actual_value < minimum_value:
            status = "Deviation"
            shortfall = minimum_value - actual_value

        else:
            status = "Compliant"
            shortfall = 0

        results[field] = {
            "actual_value": actual_value,
            "unit": standard["unit"],
            "required_minimum": minimum_value,
            "shortfall": shortfall,
            "assessment": status,
            "evidence": term["evidence"],
            "clause_reference": term["clause_reference"],
            "conditions": term.get("conditions", ""),
        }

    statuses = [
        result["assessment"]
        for result in results.values()
    ]

    if "Needs review" in statuses:
        overall_status = "Needs review"
    elif "Deviation" in statuses:
        overall_status = "Deviation"
    else:
        overall_status = "Compliant"

    return {
        "supplier_name": extraction["supplier_name"]["value"],
        "terms": results,
        "overall_status": overall_status,
    }
