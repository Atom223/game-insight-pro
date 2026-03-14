from fastapi import APIRouter, Depends, UploadFile, File, Form, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
import uuid
import os
import aiofiles

from app.db.database import get_db
from app.config import settings
from app.models.upload import Upload as UploadModel, File as FileModel
from app.utils.file_utils import validate_file, get_file_extension

router = APIRouter()

@router.post("/upload")
async def upload_files(
    files: List[UploadFile] = File(...),
    game_name: Optional[str] = Form(None),
    game_desc: Optional[str] = Form(None),
    db: Session = Depends(get_db)
):
    """上传文件"""
    
    # 创建上传记录
    upload_id = str(uuid.uuid4())
    upload = UploadModel(
        upload_id=upload_id,
        user_id=1,  # 暂时硬编码，后续添加认证
        game_name=game_name,
        game_desc=game_desc,
        total_files=len(files)
    )
    
    db.add(upload)
    db.flush()
    
    # 保存文件
    saved_files = []
    total_size = 0
    
    for file in files:
        try:
            # 验证文件
            validate_file(file, settings.MAX_FILE_SIZE, settings.ALLOWED_EXTENSIONS)
            
            # 生成文件名
            file_id = str(uuid.uuid4())
            ext = get_file_extension(file.filename)
            stored_filename = f"{file_id}{ext}"
            file_path = os.path.join(settings.UPLOAD_DIR, stored_filename)
            
            # 异步保存文件
            async with aiofiles.open(file_path, 'wb') as f:
                content = await file.read()
                await f.write(content)
            
            file_size = len(content)
            total_size += file_size
            
            # 判断文件类型
            content_type = file.content_type or "application/octet-stream"
            file_type = "image" if content_type.startswith("image/") else "video"
            
            # 创建文件记录
            file_record = FileModel(
                file_id=file_id,
                upload_id=upload_id,
                original_filename=file.filename,
                stored_filename=stored_filename,
                file_path=file_path,
                file_size=file_size,
                content_type=content_type,
                file_type=file_type
            )
            
            db.add(file_record)
            
            saved_files.append({
                "file_id": file_id,
                "filename": file.filename,
                "size": file_size,
                "type": file_type,
                "url": f"/uploads/{stored_filename}"
            })
            
        except Exception as e:
            # 清理已上传的文件
            for saved_file in saved_files:
                try:
                    stored_name = saved_file["url"].split("/")[-1]
                    os.remove(os.path.join(settings.UPLOAD_DIR, stored_name))
                except Exception:
                    pass
            raise HTTPException(status_code=400, detail=str(e))
    
    # 更新上传记录
    upload.total_size = total_size
    upload.status = "completed"
    db.commit()
    
    return {
        "code": 200,
        "message": "上传成功",
        "data": {
            "upload_id": upload_id,
            "total_files": len(saved_files),
            "total_size": total_size,
            "files": saved_files
        }
    }

@router.get("/upload/{upload_id}")
async def get_upload(
    upload_id: str,
    db: Session = Depends(get_db)
):
    """获取上传记录"""
    upload = db.query(UploadModel).filter(
        UploadModel.upload_id == upload_id
    ).first()
    
    if not upload:
        raise HTTPException(status_code=404, detail="上传记录不存在")
    
    files = []
    for file in upload.files:
        files.append({
            "file_id": file.file_id,
            "filename": file.original_filename,
            "size": file.file_size,
            "type": file.file_type,
            "url": f"/uploads/{file.stored_filename}"
        })
    
    return {
        "code": 200,
        "data": {
            "upload_id": upload.upload_id,
            "game_name": upload.game_name,
            "game_desc": upload.game_desc,
            "total_files": upload.total_files,
            "total_size": upload.total_size,
            "status": upload.status,
            "created_at": upload.created_at.isoformat(),
            "files": files
        }
    }
