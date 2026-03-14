from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional
import uuid
import threading
import asyncio
from datetime import datetime

from app.db.database import get_db
from app.models.task import AnalysisTask, TaskStatus, AnalysisLevel
from app.models.upload import Upload

router = APIRouter()


class AnalysisRequest(BaseModel):
    upload_id: str
    level: str
    game_name: Optional[str] = None
    game_desc: Optional[str] = None


def _run_task_in_thread(task_id: str):
    """在独立线程中运行分析任务"""
    from app.services.analysis_service import process_analysis
    asyncio.run(process_analysis(task_id))


@router.post("/analyze")
async def create_analysis(
    request: AnalysisRequest,
    db: Session = Depends(get_db)
):
    """创建分析任务"""

    # 验证上传记录
    upload = db.query(Upload).filter(
        Upload.upload_id == request.upload_id
    ).first()

    if not upload:
        raise HTTPException(status_code=404, detail="上传记录不存在")

    # 验证分析等级
    try:
        level = AnalysisLevel(request.level.lower())
    except ValueError:
        raise HTTPException(status_code=400, detail="无效的分析等级，可选: simple / complex / deep")

    # 创建任务记录
    task_id = str(uuid.uuid4())
    task = AnalysisTask(
        task_id=task_id,
        user_id=upload.user_id,
        upload_id=request.upload_id,
        level=level,
        game_name=request.game_name or upload.game_name,
        game_desc=request.game_desc or upload.game_desc,
        status=TaskStatus.PENDING
    )

    db.add(task)
    db.commit()
    db.refresh(task)

    # 在独立守护线程中启动分析，不阻塞响应
    thread = threading.Thread(target=_run_task_in_thread, args=(task_id,), daemon=True)
    thread.start()

    return {
        "code": 200,
        "message": "任务创建成功",
        "data": {
            "task_id": task_id,
            "status": task.status.value,
            "level": task.level.value,
            "created_at": task.created_at.isoformat()
        }
    }


@router.get("/analyze/progress/{task_id}")
async def get_progress(
    task_id: str,
    db: Session = Depends(get_db)
):
    """查询分析进度"""

    task = db.query(AnalysisTask).filter(
        AnalysisTask.task_id == task_id
    ).first()

    if not task:
        raise HTTPException(status_code=404, detail="任务不存在")

    return {
        "code": 200,
        "data": {
            "task_id": task.task_id,
            "status": task.status.value,
            "progress": task.progress,
            "current_step": task.current_step,
            "report_id": task.report_id,
            "error_message": task.error_message
        }
    }


@router.get("/analyze/list")
async def list_tasks(
    skip: int = 0,
    limit: int = 10,
    db: Session = Depends(get_db)
):
    """获取任务列表"""

    tasks = db.query(AnalysisTask).order_by(
        AnalysisTask.created_at.desc()
    ).offset(skip).limit(limit).all()

    result = []
    for task in tasks:
        result.append({
            "task_id": task.task_id,
            "game_name": task.game_name,
            "level": task.level.value,
            "status": task.status.value,
            "progress": task.progress,
            "created_at": task.created_at.isoformat(),
            "completed_at": task.completed_at.isoformat() if task.completed_at else None
        })

    return {
        "code": 200,
        "data": {
            "tasks": result,
            "total": len(result)
        }
    }
