from pydantic import BaseModel, Field


class WorkflowCreateRequest(BaseModel):
    tenant_id: str = Field(default="default-tenant")
    workflow_type: str = Field(default="company_due_diligence")
    company_name: str = Field(..., min_length=1, examples=["Almedia GmbH"])
    domain: str = Field(..., min_length=3, examples=["almedia.co"])
    notes: str | None = None


class CompanyDossier(BaseModel):
    company_name: str
    domain: str
    registry_status: str
    headcount_estimate: str
    tech_stack_signals: list[str]
    icp_fit_summary: str
    confidence_score: float = Field(ge=0.0, le=1.0)
    recommended_action: str


class ApprovalDecisionRequest(BaseModel):
    approved: bool
    reviewer_note: str | None = None
