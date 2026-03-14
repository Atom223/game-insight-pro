from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Enum as SQLEnum, JSON
from sqlalchemy.orm import relationship
from datetime import datetime

from app.db.database import Base
from app.models.task import AnalysisLevel

class Report(Base):
    __tablename__ = "reports"

    id = Column(Integer, primary_key=True, index=True)
    report_id = Column(String(36), unique=True, index=True)
    task_id = Column(String(36), ForeignKey("analysis_tasks.task_id"))
    user_id = Column(Integer, ForeignKey("users.id"))
    
    level = Column(SQLEnum(AnalysisLevel), default=AnalysisLevel.simple)
    game_name = Column(String(100))
    content = Column(JSON)  # 存储分析结果 JSON
    
    view_count = Column(Integer, default=0)
    export_count = Column(Integer, default=0)
    share_count = Column(Integer, default=0)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    last_viewed_at = Column(DateTime)
    
    user = relationship("User", back_populates="reports")
