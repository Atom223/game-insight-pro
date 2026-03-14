from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.models.report import Report
from app.models.task import AnalysisTask
from typing import Optional
from datetime import datetime

router = APIRouter()

@router.get("/report/by-task/{task_id}")
async def get_report_by_task(
    task_id: str,
    db: Session = Depends(get_db)
):
    """根据任务ID获取报告"""
    
    # 首先检查任务是否存在
    task = db.query(AnalysisTask).filter(AnalysisTask.task_id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="任务不存在")
        
    # 获取报告
    report = db.query(Report).filter(Report.task_id == task_id).first()
    
    if not report:
        raise HTTPException(status_code=404, detail="报告尚未生成")
        
    # 更新浏览次数
    report.view_count += 1
    report.last_viewed_at = datetime.utcnow()
    db.commit()
    
    return {
        "code": 200,
        "data": {
            "report_id": report.report_id,
            "task_id": report.task_id,
            "level": report.level.value,
            "game_name": report.game_name,
            "content": report.content,
            "created_at": report.created_at.isoformat(),
            "view_count": report.view_count
        }
    }

@router.get("/report/{report_id}")
async def get_report(
    report_id: str,
    db: Session = Depends(get_db)
):
    """根据报告ID获取报告"""
    
    report = db.query(Report).filter(Report.report_id == report_id).first()
    
    if not report:
        raise HTTPException(status_code=404, detail="报告不存在")
        
    # 更新浏览次数
    report.view_count += 1
    report.last_viewed_at = datetime.utcnow()
    db.commit()
    
    return {
        "code": 200,
        "data": {
            "report_id": report.report_id,
            "task_id": report.task_id,
            "level": report.level.value,
            "game_name": report.game_name,
            "content": report.content,
            "created_at": report.created_at.isoformat(),
            "view_count": report.view_count
        }
    }
