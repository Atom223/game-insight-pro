from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from datetime import datetime

from app.db.database import Base

class Upload(Base):
    __tablename__ = "uploads"

    id = Column(Integer, primary_key=True, index=True)
    upload_id = Column(String(36), unique=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    game_name = Column(String(100))
    game_desc = Column(Text)
    
    status = Column(String(20), default="pending")  # pending, processing, completed, failed
    total_files = Column(Integer, default=0)
    total_size = Column(Integer, default=0)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    
    user = relationship("User", back_populates="uploads")
    files = relationship("File", back_populates="upload")
    tasks = relationship("AnalysisTask", back_populates="upload")

class File(Base):
    __tablename__ = "files"

    id = Column(Integer, primary_key=True, index=True)
    file_id = Column(String(36), unique=True, index=True)
    upload_id = Column(String(36), ForeignKey("uploads.upload_id"))
    
    original_filename = Column(String(255))
    stored_filename = Column(String(255))
    file_path = Column(String(500))
    file_size = Column(Integer)
    content_type = Column(String(100))
    file_type = Column(String(20))  # image, video
    
    created_at = Column(DateTime, default=datetime.utcnow)
    
    upload = relationship("Upload", back_populates="files")
