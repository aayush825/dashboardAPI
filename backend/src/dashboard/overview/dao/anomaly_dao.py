from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc
from typing import List
from src.dashboard.overview.model.anomaly_model import AWSAnomaly


class AnomalyDAO:
    """Data Access Object for AWS anomaly table"""
    
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def get_aws_anomalies(self, limit: int = 10) -> List[AWSAnomaly]:
        """Fetch recent AWS anomalies"""
        query = select(AWSAnomaly).order_by(desc(AWSAnomaly.anomaly_date)).limit(limit)
        result = await self.db.execute(query)
        return result.scalars().all()
