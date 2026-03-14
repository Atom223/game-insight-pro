import random
from typing import List, Dict

class MockAnalyzer:
    """模拟分析器（用于演示，实际应使用真实的AI模型）"""
    
    def __init__(self):
        self.styles = ['二次元', '国风', '写实', '卡通', '像素', '赛博朋克']
        self.gameplays = ['RPG', '动作', '策略', '卡牌', '射击', '模拟']
        self.themes = ['奇幻冒险', '科幻未来', '武侠仙侠', '现代都市', '末世生存']
    
    def analyze_style(self, file_paths: List[str]) -> Dict:
        """分析美术风格"""
        return {
            'primary_style': random.choice(self.styles),
            'confidence': round(random.uniform(0.7, 0.95), 2),
            'color_scheme': random.choice(['暖色调', '冷色调', '高饱和度']),
            'saturation': round(random.uniform(50, 200), 1),
            'brightness': round(random.uniform(100, 200), 1)
        }
    
    def analyze_gameplay(self, file_paths: List[str]) -> Dict:
        """分析玩法类型"""
        return {
            'primary_gameplay': random.choice(self.gameplays),
            'confidence': round(random.uniform(0.6, 0.9), 2),
            'ui_complexity': random.choice(['简单', '中等', '复杂'])
        }
    
    def generate_report(
        self,
        level: str,
        game_name: str,
        style_info: Dict,
        gameplay_info: Dict
    ) -> Dict:
        """生成报告"""
        
        sections = []
        
        # 第一部分：美术题材
        sections.append({
            'title': '一、游戏美术题材特点描述',
            'subsections': [
                {
                    'title': '美术风格定位',
                    'content': f'根据上传的游戏画面分析，该游戏采用{style_info["primary_style"]}美术风格，整体视觉呈现精致细腻。色彩运用以{style_info["color_scheme"]}为主，营造出独特的游戏氛围。'
                },
                {
                    'title': '题材核心元素',
                    'content': f'游戏题材聚焦于{random.choice(self.themes)}，世界观构建围绕经典元素展开。视觉符号系统具有较强的辨识度。'
                },
                {
                    'title': '美术表现亮点与不足',
                    'content': '亮点：画面精美，色彩搭配和谐，角色设计富有特色。\n不足：部分场景细节可以进一步优化，UI元素布局有待改进。'
                }
            ]
        })
        
        # 第二部分：核心玩法
        sections.append({
            'title': '二、核心玩法的优劣描述',
            'subsections': [
                {
                    'title': '核心循环机制',
                    'content': f'从画面表现推测，游戏核心玩法为{gameplay_info["primary_gameplay"]}，玩家主要通过操作角色进行游戏，目标明确，反馈机制及时。'
                },
                {
                    'title': '玩法优势',
                    'content': '• 趣味性：玩法设计新颖，具有一定创新性\n• 留存性：核心循环设计合理，具备长期留存潜力\n• 传播性：玩法易于理解，适合社交传播'
                },
                {
                    'title': '玩法短板',
                    'content': '• 上手门槛：新手引导需要优化\n• 重复度：长期玩法内容需要丰富\n• 平衡性：数值平衡有待调整'
                }
            ]
        })
        
        # 第三部分：商业化设计
        sections.append({
            'title': '三、商业化设计优劣描述',
            'subsections': [
                {
                    'title': '付费点设计',
                    'content': '根据界面元素分析，游戏可能的付费点包括：角色/皮肤购买、道具商城、VIP系统等。付费档位设计合理，付费引导自然。'
                },
                {
                    'title': '商业化优势',
                    'content': '• 付费转化：付费点设计合理，转化路径清晰\n• ARPPU表现：预期中等偏上\n• 付费意愿：核心玩法支撑付费意愿'
                },
                {
                    'title': '商业化短板',
                    'content': '• 付费压迫感：需要平衡付费与免费体验\n• 免费体验：免费玩家体验需要保障\n• 付费深度：长期付费深度有待挖掘'
                }
            ]
        })
        
        # 第四部分：竞品分析
        sections.append({
            'title': '四、对标竞品分析',
            'subsections': [
                {
                    'title': '竞品核心竞争力',
                    'content': '同类型头部产品在市场中占据领先地位，其核心优势在于成熟的玩法体系、精良的美术表现和完善的运营策略。'
                },
                {
                    'title': '竞品核心缺点',
                    'content': '但竞品也存在明显短板：创新不足、用户疲劳、商业化压力大等问题，这为本产品提供了差异化竞争机会。'
                }
            ]
        })
        
        # 如果是复杂版或深度版，添加优化建议
        if level in ['complex', 'deep']:
            for section in sections:
                section['subsections'].append({
                    'title': '优化方向',
                    'content': '建议从用户体验、内容丰富度、商业化平衡等方面进行持续优化，打造差异化竞争优势。'
                })
        
        return {
            'sections': sections,
            'summary': {
                'style': style_info['primary_style'],
                'gameplay': gameplay_info['primary_gameplay'],
                'overall_score': round(random.uniform(7.0, 9.0), 1)
            }
        }
