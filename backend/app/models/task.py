from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Enum as SQLEnum, Float
from sqlalchemy.orm import relationship
from datetime import datetime
import enum

from app.db.database import Base

class TaskStatus(enum.Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"

class AnalysisLevel(enum.Enum):
    simple = "simple"
    complex = "complex"
    deep = "deep"

class AnalysisTask(Base):
    __tablename__ = "analysis_tasks"

    id = Column(Integer, primary_key=True, index=True)
    task_id = Column(String(36), unique=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    upload_id = Column(String(36), ForeignKey("uploads.upload_id"))
    
    level = Column(SQLEnum(AnalysisLevel), default=AnalysisLevel.simple)
    game_name = Column(String(100))
    game_desc = Column(String(500))
    
    status = Column(SQLEnum(TaskStatus), default=TaskStatus.PENDING)
    progress = Column(Integer, default=0)
    current_step = Column(String(100))
    report_id = Column(String(36))
    error_message = Column(String(500))
    
    processing_time = Column(Integer)  # 处理耗时(秒)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    started_at = Column(DateTime)
    completed_at = Column(DateTime)
    
    user = relationship("User", back_populates="tasks")
    upload = relationship("Upload", back_populates="tasks")
