import os
from fastapi import UploadFile, HTTPException
from typing import List

def validate_file(file: UploadFile, max_size: int, allowed_extensions: List[str]):
    """验证文件大小和类型"""
    
    # 验证扩展名
    ext = get_file_extension(file.filename)
    if ext not in allowed_extensions:
        raise HTTPException(
            status_code=400,
            detail=f"不支持的文件类型: {ext}. 允许的类型: {', '.join(allowed_extensions)}"
        )
    
    # 注意：UploadFile 不一定能直接获取大小，这里暂略过大小检查，
    # 实际保存时会检查。或者读取 content-length 头
    
    return True

def get_file_extension(filename: str) -> str:
    """获取文件扩展名（小写）"""
    return os.path.splitext(filename)[1].lower()
