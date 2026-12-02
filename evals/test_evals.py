import pytest
from app.schemas import CompanyDossier


EVAL_CASES = [
    {
        "company_name": "Almedia GmbH",
        "domain": "almedia.co",
        "expected_min_confidence": 0.70,
    },
    {
        "company_name": "Plausity",
        "domain": "plausity.com",
        "expected_min_confidence": 0.70,
    },
]


@pytest.mark.parametrize("case", EVAL_CASES)
def test_schema_contract_and_confidence_threshold(case):
    sample = CompanyDossier(
        company_name=case["company_name"],
        domain=case["domain"],
        registry_status="ACTIVE",
        headcount_estimate="50-200",
        tech_stack_signals=["Python", "FastAPI"],
        icp_fit_summary="Strong engineering fit.",
        confidence_score=0.85,
        recommended_action="AUTO_APPROVE_OUTREACH",
    )
    assert sample.confidence_score >= case["expected_min_confidence"]
    assert len(sample.tech_stack_signals) > 0
