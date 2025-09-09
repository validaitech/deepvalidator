from sqlalchemy import Column, Integer, String, Text, DateTime, JSON, Boolean
from sqlalchemy.sql import func

from app.core.database import Base

class ValidationRule(Base):
    __tablename__ = "validation_rules"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False, index=True)
    rule_type = Column(String(100), nullable=False)  # schema, quality, drift, hallucination, etc.
    category = Column(String(100), nullable=False)  # data, model, rag, summarization
    
    description = Column(Text)
    rule_config = Column(JSON, nullable=False)
    severity = Column(String(50), default="medium")  # low, medium, high, critical
    
    is_active = Column(Boolean, default=True)
    is_builtin = Column(Boolean, default=False)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    def __repr__(self):
        return f"<ValidationRule(id={self.id}, name='{self.name}', type='{self.rule_type}')>"
