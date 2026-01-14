from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from src.database.connection import get_db
from src.dashboard.overview.model.anomaly_schema import (
    RecentAnomalySuccessResponse,
    ErrorResponse
)
from src.dashboard.overview.service.anomaly_service import AnomalyService
from src.auth.dependencies import get_current_user


router = APIRouter(prefix="/api/v1/overview/top-updates", tags=["Top Updates"])


@router.post(
    "/recent-anomalies",
    response_model=RecentAnomalySuccessResponse,
    responses={
        401: {"model": ErrorResponse, "description": "Unauthorized"},
        500: {"model": ErrorResponse, "description": "Internal server error"}
    },
    summary="Get Recent AWS Anomalies",
    description="Fetch recent AWS cost anomalies. "
                "Anomalies show unexpected spikes or declines in cloud costs."
)
async def get_recent_anomalies(
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """
    Get recent AWS anomalies.
    
    **Response:**
    - `date`: Anomaly date in DD-MM-YYYY format
    - `platform_name`: AWS
    - `description`: Reason for the anomaly
    - `value`: Actual cost with percentage (e.g., "$450 (40%)")
    - `valueLabel`: "Unexpected Spike" for positive deviation, "Decline Spike" for negative
    """
    try:
        service = AnomalyService(db)
        response = await service.get_recent_anomalies()
        return response
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "status_code": 500,
                "error": "INTERNAL_SERVER_ERROR",
                "message": "An unexpected error occurred",
                "details": "Please try again later or contact support"
            }
        )
