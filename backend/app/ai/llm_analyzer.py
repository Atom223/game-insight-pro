import base64
import json
import os
from typing import List, Dict, Optional

# 尝试导入 OpenAI
try:
    from openai import OpenAI
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False

from app.config import settings


def encode_image_to_base64(image_path: str) -> Optional[str]:
    """将图片编码为 base64"""
    try:
        with open(image_path, "rb") as f:
            return base64.b64encode(f.read()).decode("utf-8")
    except Exception as e:
        print(f"图片编码失败: {e}")
        return None


def get_image_media_type(file_path: str) -> str:
    """根据文件扩展名获取 MIME 类型"""
    ext = os.path.splitext(file_path)[1].lower()
    mapping = {
        ".jpg": "image/jpeg",
        ".jpeg": "image/jpeg",
        ".png": "image/png",
        ".gif": "image/gif",
        ".webp": "image/webp",
    }
    return mapping.get(ext, "image/jpeg")


class LLMAnalyzer:
    """基于大模型的游戏分析器"""

    LEVEL_PROMPTS = {
        "simple": """
你是一位专业的游戏产品分析师，请根据用户上传的游戏截图进行分析，生成【简单版报告】。

报告结构如下（必须严格按照 JSON 格式输出）：
{
  "sections": [
    {
      "title": "一、游戏美术题材特点描述",
      "subsections": [
        {"title": "美术风格定位", "content": "..."},
        {"title": "题材核心元素", "content": "..."},
        {"title": "美术表现亮点与不足", "content": "..."}
      ]
    },
    {
      "title": "二、核心玩法的优劣描述",
      "subsections": [
        {"title": "核心循环机制", "content": "..."},
        {"title": "玩法优势", "content": "..."},
        {"title": "玩法短板", "content": "..."}
      ]
    },
    {
      "title": "三、商业化设计优劣描述",
      "subsections": [
        {"title": "付费点设计", "content": "..."},
        {"title": "商业化优势", "content": "..."},
        {"title": "商业化短板", "content": "..."}
      ]
    },
    {
      "title": "四、对标竞品分析",
      "subsections": [
        {"title": "竞品核心竞争力", "content": "..."},
        {"title": "竞品核心缺点", "content": "..."}
      ]
    }
  ],
  "summary": {
    "style": "美术风格",
    "gameplay": "玩法类型",
    "overall_score": 8.0
  }
}

注意：
1. 内容要专业、客观，基于图片实际内容分析
2. 使用中文输出
3. overall_score 为 0-10 分制
4. 只返回 JSON，不要有其他文字
""",
        "complex": """
你是一位资深游戏产品分析师，请根据用户上传的游戏截图生成【复杂版报告（优化建议版）】。

报告结构如下（必须严格按照 JSON 格式输出）：
{
  "sections": [
    {
      "title": "一、游戏美术题材特点分析及优化方向",
      "subsections": [
        {"title": "美术题材用户接受度分析", "content": "..."},
        {"title": "现有美术表现的核心问题梳理", "content": "..."},
        {"title": "针对性优化方向", "content": "..."}
      ]
    },
    {
      "title": "二、核心玩法的优劣描述及优化方向",
      "subsections": [
        {"title": "玩法数据表现佐证", "content": "..."},
        {"title": "玩法痛点根源分析", "content": "..."},
        {"title": "优化方案", "content": "..."}
      ]
    },
    {
      "title": "三、商业化设计优劣描述及优化方向",
      "subsections": [
        {"title": "商业化数据复盘", "content": "..."},
        {"title": "商业化矛盾点分析", "content": "..."},
        {"title": "优化建议", "content": "..."}
      ]
    },
    {
      "title": "四、对标竞品分析及优化方向",
      "subsections": [
        {"title": "竞品核心优势拆解", "content": "..."},
        {"title": "竞品短板提炼", "content": "..."},
        {"title": "自身产品差异化优化方向", "content": "..."}
      ]
    }
  ],
  "summary": {
    "style": "美术风格",
    "gameplay": "玩法类型",
    "overall_score": 8.0
  }
}

注意：
1. 内容要专业深入，包含具体优化建议
2. 使用中文输出
3. overall_score 为 0-10 分制
4. 只返回 JSON，不要有其他文字
""",
        "deep": """
你是一位顶级游戏产品战略分析师，请根据用户上传的游戏截图生成【深度分析版报告（全维度洞察版）】。

报告结构如下（必须严格按照 JSON 格式输出）：
{
  "sections": [
    {
      "title": "一、游戏美术题材特点、用户画像分析及优化方向",
      "subsections": [
        {"title": "美术题材与目标用户匹配度分析", "content": "..."},
        {"title": "核心用户画像", "content": "..."},
        {"title": "美术优化方向", "content": "..."}
      ]
    },
    {
      "title": "二、核心玩法的优劣描述及优化方向",
      "subsections": [
        {"title": "玩法数据深度拆解", "content": "..."},
        {"title": "玩法体验问题根源挖掘", "content": "..."},
        {"title": "精细化优化方案", "content": "..."}
      ]
    },
    {
      "title": "三、商业化设计优劣描述及优化方向",
      "subsections": [
        {"title": "商业化全链路数据复盘", "content": "..."},
        {"title": "不同用户群付费行为差异分析", "content": "..."},
        {"title": "长期商业化优化策略", "content": "..."}
      ]
    },
    {
      "title": "四、对标竞品深度分析及优化方向",
      "subsections": [
        {"title": "竞品全景拆解", "content": "..."},
        {"title": "竞品优劣势精细化对比", "content": "..."},
        {"title": "自身产品差异化竞争策略", "content": "..."}
      ]
    }
  ],
  "summary": {
    "style": "美术风格",
    "gameplay": "玩法类型",
    "overall_score": 8.0
  }
}

注意：
1. 内容要极度专业深入，包含战略级建议
2. 使用中文输出
3. overall_score 为 0-10 分制
4. 只返回 JSON，不要有其他文字
"""
    }

    def __init__(self):
        self.client = None
        self.model = settings.OPENAI_MODEL
        self.api_key = settings.OPENAI_API_KEY
        self._init_client()

    def _init_client(self):
        """初始化 OpenAI 客户端"""
        if not OPENAI_AVAILABLE:
            print("⚠️  openai 包未安装，将使用模拟模式")
            return
        if not self.api_key:
            print("⚠️  OPENAI_API_KEY 未配置，将使用模拟模式")
            return
        try:
            kwargs = {"api_key": self.api_key}
            if settings.OPENAI_BASE_URL:
                # 确保 base_url 不含 /chat/completions，OpenAI SDK 会自动拼接
                base = settings.OPENAI_BASE_URL.rstrip('/')
                if base.endswith('/chat/completions'):
                    base = base[: -len('/chat/completions')]
                kwargs["base_url"] = base
                print(f"✅ 使用自定义 API 地址: {base}")
            self.client = OpenAI(**kwargs)
            print(f"✅ LLM 分析器初始化成功，模型: {self.model}")
        except Exception as e:
            print(f"⚠️  LLM 客户端初始化失败: {e}")

    def is_available(self) -> bool:
        """检查 LLM 是否可用"""
        return self.client is not None

    def _build_messages(self, file_paths: List[str], level: str, game_name: str = None, game_desc: str = None) -> List[Dict]:
        """构建消息列表，包含图片"""
        system_prompt = self.LEVEL_PROMPTS.get(level, self.LEVEL_PROMPTS["simple"])

        # 构建用户消息内容
        user_content = []

        # 添加文字说明
        text_parts = ["请分析以下游戏截图，生成专业的游戏测评报告。"]
        if game_name:
            text_parts.append(f"游戏名称：{game_name}")
        if game_desc:
            text_parts.append(f"补充说明：{game_desc}")

        user_content.append({"type": "text", "text": "\n".join(text_parts)})

        # 添加图片（只处理图片文件，最多5张）
        image_count = 0
        for file_path in file_paths:
            if image_count >= 5:
                break
            ext = os.path.splitext(file_path)[1].lower()
            if ext not in [".jpg", ".jpeg", ".png", ".gif", ".webp"]:
                continue
            b64 = encode_image_to_base64(file_path)
            if not b64:
                continue
            media_type = get_image_media_type(file_path)
            user_content.append({
                "type": "image_url",
                "image_url": {
                    "url": f"data:{media_type};base64,{b64}",
                    "detail": "high"
                }
            })
            image_count += 1

        if image_count == 0:
            user_content.append({
                "type": "text",
                "text": "（注意：未检测到有效图片，请根据游戏名称和描述进行分析）"
            })

        return [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_content}
        ]

    def _parse_response(self, content: str) -> Dict:
        """解析 LLM 返回的 JSON"""
        print(f"DEBUG: 开始解析响应，长度: {len(content)}")
        print(f"DEBUG: 前100字符: {content[:100]}")
        
        # 清理 markdown 代码块
        original_content = content
        content = content.strip()
        
        # 移除 markdown 代码块标记
        if content.startswith("```"):
            lines = content.split("\n")
            # 移除第一行（```json 或 ```）
            if lines and lines[0].startswith("```"):
                lines = lines[1:]
            # 移除最后一行（```）
            if lines and lines[-1].strip() == "```":
                lines = lines[:-1]
            content = "\n".join(lines).strip()
            print(f"DEBUG: 清理 markdown 后，长度: {len(content)}")

        # 尝试直接解析
        try:
            result = json.loads(content)
            print("DEBUG: JSON 解析成功")
            return result
        except json.JSONDecodeError as e:
            print(f"DEBUG: JSON 解析失败: {e}")
            print(f"DEBUG: 失败位置: {content[max(0, e.pos-50):e.pos+50]}")

            # 尝试使用 json_repair 修复
            print("DEBUG: JSON 解析失败，尝试使用 json_repair 修复...")
            try:
                from json_repair import repair_json
                repaired_json = repair_json(content, return_objects=True)
                if repaired_json:
                    print("DEBUG: json_repair 修复成功")
                    return repaired_json
            except ImportError:
                print("DEBUG: json_repair 未安装，跳过修复")
            except Exception as repair_e:
                print(f"DEBUG: json_repair 修复失败: {repair_e}")

        # 尝试提取 JSON 部分
        try:
            start = content.find("{")
            end = content.rfind("}") + 1
            if start != -1 and end > start:
                json_str = content[start:end]
                print(f"DEBUG: 提取 JSON 片段，长度: {len(json_str)}")
                result = json.loads(json_str)
                print("DEBUG: JSON 片段解析成功")
                return result
        except json.JSONDecodeError as e:
            print(f"DEBUG: JSON 片段解析失败: {e}")

        # 完全失败，返回原始内容
        print("DEBUG: 无法解析为 JSON，返回原始内容封装")
        print(f"DEBUG: 原始响应（前500字符）:\n{original_content[:500]}")
        
        return {
            "sections": [
                {
                    "title": "分析结果（JSON解析失败）", 
                    "subsections": [
                        {
                            "title": "原始内容", 
                            "content": f"模型返回了非JSON格式的内容。请检查后端日志查看完整响应。\n\n前500字符:\n{original_content[:500]}"
                        }
                    ]
                }
            ],
            "summary": {"style": "解析错误", "gameplay": "解析错误", "overall_score": 0.0}
        }

    def analyze(
        self,
        file_paths: List[str],
        level: str,
        game_name: str = None,
        game_desc: str = None
    ) -> Dict:
        """调用大模型进行分析"""
        import time
        start_time = time.time()
        print(f"DEBUG: [{start_time}] 开始调用 analyze, level={level}, files={len(file_paths)}")
        
        if not self.is_available():
            print("DEBUG: LLM 不可用")
            raise RuntimeError("LLM 不可用")

        try:
            build_start = time.time()
            messages = self._build_messages(file_paths, level, game_name, game_desc)
            print(f"DEBUG: [{time.time()}] 消息构建完成，耗时: {time.time() - build_start:.2f}s，包含 {len(messages)} 条消息")
            
            # ... (省略中间打印) ...

            # 根据等级设置不同的 token 限制
            # 优化：增加 token 上限以防止 JSON 截断
            max_tokens_map = {"simple": 3000, "complex": 4000, "deep": 6000}
            max_tokens = max_tokens_map.get(level, 3000)

            print(f"DEBUG: [{time.time()}] 准备发送请求到 OpenAI, model={self.model}, max_tokens={max_tokens}")
            
            req_start = time.time()
            # 设置超时时间为 600 秒 (10分钟)，防止深度分析生成慢导致超时
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                max_tokens=max_tokens,
                temperature=0.7, 
                timeout=600.0
            )
            print(f"DEBUG: [{time.time()}] 收到 OpenAI 响应，API 调用耗时: {time.time() - req_start:.2f}s")
            
            content = response.choices[0].message.content
            print(f"DEBUG: 响应内容长度: {len(content)}")
            
            parse_start = time.time()
            result = self._parse_response(content)
            print(f"DEBUG: [{time.time()}] 解析完成，耗时: {time.time() - parse_start:.2f}s")
            print(f"DEBUG: 总耗时: {time.time() - start_time:.2f}s")
            
            return result
            
        except Exception as e:
            print(f"ERROR: analyze 过程中发生异常: {e}")
            # 重新抛出异常，以便上层服务可以捕获并进行降级处理
            raise e
