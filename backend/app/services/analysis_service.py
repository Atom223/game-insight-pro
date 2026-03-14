import asyncio
import uuid
from datetime import datetime
from typing import List

from app.db.database import SessionLocal
from app.models.task import AnalysisTask, TaskStatus
from app.models.report import Report


def start_analysis_task(task_id: str):
    """启动分析任务（后台线程执行）"""
    import threading
    thread = threading.Thread(target=run_analysis_sync, args=(task_id,))
    thread.daemon = True
    thread.start()


def run_analysis_sync(task_id: str):
    """同步运行分析任务"""
    asyncio.run(process_analysis(task_id))


async def process_analysis(task_id: str):
    """处理分析任务（异步）"""
    db = SessionLocal()

    try:
        # 获取任务
        task = db.query(AnalysisTask).filter(
            AnalysisTask.task_id == task_id
        ).first()

        if not task:
            return

        # 更新任务状态为处理中
        task.status = TaskStatus.PROCESSING
        task.started_at = datetime.utcnow()
        db.commit()

        # 获取上传的文件路径
        file_paths = [f.file_path for f in task.upload.files]
        image_paths = [
            p for p in file_paths
            if any(p.lower().endswith(ext) for ext in [".jpg", ".jpeg", ".png", ".gif", ".webp"])
        ]

        level = task.level.value
        game_name = task.game_name
        game_desc = task.game_desc

        # 尝试使用大模型分析
        report_content = await run_analysis(
            task_id=task_id,
            db=db,
            file_paths=file_paths,
            image_paths=image_paths,
            level=level,
            game_name=game_name,
            game_desc=game_desc
        )

        # 保存报告
        report_id = str(uuid.uuid4())
        report = Report(
            report_id=report_id,
            task_id=task_id,
            user_id=task.user_id,
            level=level,
            game_name=game_name,
            content=report_content
        )
        db.add(report)

        # 完成任务
        task.status = TaskStatus.COMPLETED
        task.progress = 100
        task.current_step = "分析完成"
        task.report_id = report_id
        task.completed_at = datetime.utcnow()
        if task.started_at:
            task.processing_time = int(
                (task.completed_at - task.started_at).total_seconds()
            )
        db.commit()

    except Exception as e:
        # 任务失败
        print(f"❌ 分析任务失败: {e}")
        import traceback
        traceback.print_exc()
        try:
            task = db.query(AnalysisTask).filter(
                AnalysisTask.task_id == task_id
            ).first()
            if task:
                task.status = TaskStatus.FAILED
                task.error_message = str(e)
                task.completed_at = datetime.utcnow()
                db.commit()
        except Exception:
            pass
    finally:
        db.close()


async def run_analysis(
    task_id: str,
    db,
    file_paths: List[str],
    image_paths: List[str],
    level: str,
    game_name: str,
    game_desc: str
) -> dict:
    """执行分析，优先使用大模型，降级到模拟分析器"""

    from app.config import settings

    use_llm = bool(settings.OPENAI_API_KEY)

    if use_llm:
        return await run_llm_analysis(
            task_id, db, file_paths, image_paths, level, game_name, game_desc
        )
    else:
        return await run_mock_analysis(
            task_id, db, file_paths, level, game_name
        )


async def run_llm_analysis(
    task_id: str,
    db,
    file_paths: List[str],
    image_paths: List[str],
    level: str,
    game_name: str,
    game_desc: str
) -> dict:
    """使用大模型进行分析"""
    from app.ai.llm_analyzer import LLMAnalyzer

    analyzer = LLMAnalyzer()

    if not analyzer.is_available():
        # 大模型不可用，降级到模拟
        print("⚠️  大模型不可用，降级到模拟分析")
        return await run_mock_analysis(task_id, db, file_paths, level, game_name)

    # 步骤 1: 图像预处理
    await _update_progress(db, task_id, 15, "正在读取游戏画面...")
    await asyncio.sleep(0.5)

    # 步骤 2: 调用大模型分析
    await _update_progress(db, task_id, 30, "AI 正在识别游戏风格...")

    level_labels = {
        "simple": "简单版（基础信息）",
        "complex": "复杂版（优化建议）",
        "deep": "深度版（全维度洞察）"
    }
    await _update_progress(
        db, task_id, 50,
        f"大模型正在生成{level_labels.get(level, '')}报告..."
    )

    # 在线程池中运行同步的 LLM 调用
    loop = asyncio.get_event_loop()
    try:
        report_content = await loop.run_in_executor(
            None,
            lambda: analyzer.analyze(
                file_paths=file_paths,
                level=level,
                game_name=game_name,
                game_desc=game_desc
            )
        )
    except Exception as e:
        print(f"❌ 大模型调用失败: {e}")
        import traceback
        traceback.print_exc()
        # 降级到模拟分析
        print("⚠️  降级到模拟分析")
        return await run_mock_analysis(task_id, db, file_paths, level, game_name)

    await _update_progress(db, task_id, 85, "正在整理报告内容...")
    await asyncio.sleep(0.5)
    await _update_progress(db, task_id, 95, "报告生成完成，正在保存...")
    await asyncio.sleep(0.3)

    return report_content


async def run_mock_analysis(
    task_id: str,
    db,
    file_paths: List[str],
    level: str,
    game_name: str
) -> dict:
    """使用模拟分析器（无 API Key 时的降级方案）"""
    from app.ai.mock_analyzer import MockAnalyzer

    analyzer = MockAnalyzer()

    await _update_progress(db, task_id, 20, "正在识别游戏画面...")
    await asyncio.sleep(1.5)

    await _update_progress(db, task_id, 40, "分析美术风格与题材...")
    await asyncio.sleep(1.5)
    style_info = analyzer.analyze_style(file_paths)

    await _update_progress(db, task_id, 60, "解析核心玩法机制...")
    await asyncio.sleep(1.5)
    gameplay_info = analyzer.analyze_gameplay(file_paths)

    await _update_progress(db, task_id, 80, "评估商业化设计...")
    await asyncio.sleep(1)

    await _update_progress(db, task_id, 95, "生成分析报告...")
    await asyncio.sleep(0.5)

    return analyzer.generate_report(
        level=level,
        game_name=game_name,
        style_info=style_info,
        gameplay_info=gameplay_info
    )


async def _update_progress(db, task_id: str, progress: int, message: str):
    """更新任务进度"""
    task = db.query(AnalysisTask).filter(
        AnalysisTask.task_id == task_id
    ).first()
    if task:
        task.progress = progress
        task.current_step = message
        db.commit()
