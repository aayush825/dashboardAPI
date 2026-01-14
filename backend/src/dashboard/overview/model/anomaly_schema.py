from pydantic import BaseModel
from typing import List, Optional


class AnomalyData(BaseModel):
    """Single anomaly data item"""
    date: str  # Format: DD-MM-YYYY
    platform_name: str  # AWS
    description: str  # reason from table
    value: str  # e.g., "$450 (40%)"
    valueLabel: str  # "Unexpected Spike" or "Decline Spike"


class RecentAnomalySuccessResponse(BaseModel):
    """Success response schema"""
    status_code: int = 200
    message: str = "Data Received Successfully"
    status: bool = True
    data: List[AnomalyData]


class ErrorResponse(BaseModel):
    """Error response schema"""
    status_code: int
    error: str
    message: str
    details: Optional[str] = None
    retry_after_seconds: Optional[int] = None
