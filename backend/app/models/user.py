from sqlalchemy import Column, Integer, String, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime

from app.db.database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, index=True)
    email = Column(String(100), unique=True, index=True)
    hashed_password = Column(String(100))
    
    created_at = Column(DateTime, default=datetime.utcnow)
    
    uploads = relationship("Upload", back_populates="user")
    tasks = relationship("AnalysisTask", back_populates="user")
    reports = relationship("Report", back_populates="user")
