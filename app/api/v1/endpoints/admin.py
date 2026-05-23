from fastapi import APIRouter, Depends

from app.api.dependencies import get_policy_service
from app.application.use_cases.submit_feedback import PolicyService
from app.schemas.feedback import PolicyListResponse, PolicyResetRequest

router = APIRouter()


@router.get("/policies", response_model=PolicyListResponse)
def list_policies(service: PolicyService = Depends(get_policy_service)) -> PolicyListResponse:
    return service.list_policies()


@router.post("/policies/reset")
def reset_policies(
    payload: PolicyResetRequest,
    service: PolicyService = Depends(get_policy_service),
) -> dict[str, str]:
    if not payload.confirm:
        return {"status": "reset_cancelled"}
    return service.reset()
