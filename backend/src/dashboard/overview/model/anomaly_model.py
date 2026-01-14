from sqlalchemy import Column, String, Numeric, Date, Text, TIMESTAMP
from sqlalchemy.sql import func
from src.database.connection import Base


class AWSAnomaly(Base):
    """SQLAlchemy model for aws_anomaly table"""
    __tablename__ = "aws_anomaly"

    anomaly_date = Column(Date, primary_key=True)
    service_name = Column(Text, primary_key=True)
    region = Column(Text)
    actual_cost = Column(Numeric(18, 6))
    lower_limit = Column(Numeric(18, 6))
    upper_limit = Column(Numeric(18, 6))
    anomaly_type = Column(Text)
    reason = Column(Text)
    created_at = Column(TIMESTAMP(timezone=True), server_default=func.now())
    updated_at = Column(TIMESTAMP(timezone=True), server_default=func.now(), onupdate=func.now())
