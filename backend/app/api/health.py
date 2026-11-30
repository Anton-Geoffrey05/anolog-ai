from fastapi import APIRouter

from backend.app.schemas.common import APIResponse


router = APIRouter()


@router.get("/health", response_model=APIResponse)
def health_check():

    return APIResponse(
        success=True,
        message="Backend is running successfully",
        data={
            "status": "healthy",
            "application": "OpsSage AI"
        }
    )