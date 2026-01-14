from sqlalchemy.ext.asyncio import AsyncSession
from typing import List
from decimal import Decimal
from src.dashboard.overview.dao.anomaly_dao import AnomalyDAO
from src.dashboard.overview.model.anomaly_schema import AnomalyData, RecentAnomalySuccessResponse


class AnomalyService:
    """Service layer for AWS anomaly operations"""
    
    def __init__(self, db: AsyncSession):
        self.dao = AnomalyDAO(db)
    
    def _calculate_percentage_and_label(
        self, 
        actual_cost: Decimal, 
        lower_limit: Decimal, 
        upper_limit: Decimal
    ) -> tuple[float, str]:
        """
        Calculate percentage deviation and determine spike label.
        
        If actual_cost > upper_limit: positive percentage (Unexpected Spike)
        If actual_cost < lower_limit: negative percentage (Decline Spike)
        
        Percentage calculation:
        - For spike: ((actual_cost - upper_limit) / upper_limit) * 100
        - For decline: ((lower_limit - actual_cost) / lower_limit) * 100
        """
        if actual_cost is None or upper_limit is None or lower_limit is None:
            return 0.0, "Unknown"
        
        actual = float(actual_cost)
        upper = float(upper_limit)
        lower = float(lower_limit)
        
        if upper == 0 and lower == 0:
            return 0.0, "Unknown"
        
        # Calculate midpoint as baseline
        midpoint = (upper + lower) / 2 if (upper + lower) > 0 else 1
        
        if actual > upper:
            # Positive spike - cost exceeds upper limit
            if upper > 0:
                percentage = ((actual - upper) / upper) * 100
            else:
                percentage = ((actual - midpoint) / midpoint) * 100 if midpoint > 0 else 0
            return round(percentage, 0), "Unexpected Spike"
        elif actual < lower:
            # Decline - cost below lower limit
            if lower > 0:
                percentage = ((lower - actual) / lower) * 100
            else:
                percentage = 0
            return round(percentage, 0), "Decline Spike"
        else:
            # Within normal range
            return 0.0, "Normal"
    
    def _format_value(self, actual_cost: Decimal, percentage: float) -> str:
        """Format value as '$450 (40%)'"""
        if actual_cost is None:
            return "$0 (0%)"
        cost = float(actual_cost)
        return f"${cost:,.0f} ({int(percentage)}%)"
    
    def _format_date(self, date) -> str:
        """Format date as DD-MM-YYYY"""
        if date is None:
            return ""
        return date.strftime("%d-%m-%Y")
    
    def _transform_anomaly(self, anomaly) -> AnomalyData:
        """Transform database anomaly record to response format"""
        percentage, label = self._calculate_percentage_and_label(
            anomaly.actual_cost,
            anomaly.lower_limit,
            anomaly.upper_limit
        )
        
        return AnomalyData(
            date=self._format_date(anomaly.anomaly_date),
            platform_name="AWS",
            description=anomaly.reason or "",
            value=self._format_value(anomaly.actual_cost, percentage),
            valueLabel=label
        )
    
    async def get_recent_anomalies(self, limit: int = 10) -> RecentAnomalySuccessResponse:
        """
        Get recent AWS anomalies.
        
        Args:
            limit: Maximum number of records to return
        
        Returns:
            RecentAnomalySuccessResponse with formatted anomaly data
        """
        anomaly_data: List[AnomalyData] = []
        
        anomalies = await self.dao.get_aws_anomalies(limit)
        for anomaly in anomalies:
            anomaly_data.append(self._transform_anomaly(anomaly))
        
        return RecentAnomalySuccessResponse(
            status_code=200,
            message="Data Received Successfully",
            status=True,
            data=anomaly_data
        )
