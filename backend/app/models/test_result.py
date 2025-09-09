from sqlalchemy import Column, Integer, String, Text, DateTime, JSON, ForeignKey, Float, Boolean
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship

from app.core.database import Base

class TestResult(Base):
    __tablename__ = "test_results"
    
    id = Column(Integer, primary_key=True, index=True)
    test_run_id = Column(Integer, ForeignKey("test_runs.id"), nullable=False)
    test_name = Column(String(255), nullable=False)
    test_type = Column(String(100), nullable=False)
    
    status = Column(String(50), nullable=False)  # passed, failed, error, skipped
    passed = Column(Boolean, default=False)
    
    input_data = Column(JSON)
    expected_output = Column(JSON)
    actual_output = Column(JSON)
    
    metrics = Column(JSON, default={})
    error_message = Column(Text)
    execution_time = Column(Float, default=0.0)  # in seconds
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    test_run = relationship("TestRun", back_populates="test_results")
    
    def __repr__(self):
        return f"<TestResult(id={self.id}, test_name='{self.test_name}', status='{self.status}')>"
