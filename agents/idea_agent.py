"""Part 1: Idea Exploration Layer - SubAgentA and SubAgentB."""

import json
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, asdict

from .base_agent import BaseAgent, console
from config import CourseConfig, UserProfile
from rich.panel import Panel
from rich.table import Table


@dataclass
class Idea:
    """Represents a paper idea."""
    title: str
    angle: str
    core_argument: str
    significance: str
    materials: str
    outline: List[str]
    
    def to_dict(self) -> Dict:
        return asdict(self)


class IdeaGeneratorAgent(BaseAgent):
    """
    SubAgentA: Generates multiple paper ideas based on the course configuration.
    围绕母题生成多个切入点，做到以小见大，微言大义。
    """
    
    def __init__(self, **kwargs):
        super().__init__(name="IdeaGenerator(A)", **kwargs)
    
    def generate_ideas(
        self,
        course_config: CourseConfig,
        user_profile: Optional[UserProfile] = None,
        additional_requirements: str = "",
        max_attempts: int = 3,
        num_ideas: int = 3,
    ) -> List[Idea]:
        """Generate multiple paper ideas."""
        self.log(f"为【{course_config.name}】生成 {num_ideas} 个论文选题想法...", style="cyan")
        
        if user_profile:
            self.log(f"用户背景: {user_profile.major} | 兴趣: {', '.join(user_profile.interests)}", style="blue")
        
        context = course_config.to_prompt_context(user_profile)
        
        system_prompt = f"""你是一位专业的{course_config.domain}研究专家，擅长从独特的角度切入学术研究。
你的任务是为{course_config.name}课程论文生成有深度、有创意的选题想法。

{context}

选题原则：
1. 选题范围：{course_config.domain}{'，时间范围' + course_config.time_period if course_config.time_period else ''}
2. {course_config.topic_guidance}
3. 鼓励原创思考和独立观点
4. 避免过于宏大或陈词滥调的题目
5. 题目要具体、有研究价值、在本科生能力范围内可完成

每个想法需要包含：
- 标题：简洁有力的论文题目
- 切入角度：说明从什么具体角度切入
- 核心论点：论文的主要观点
- 研究意义：为什么这个选题有价值
- 可用材料：可以利用的文献、史料或案例
- 论文大纲：4-5个主要章节的简要说明"""

        user_prompt = f"""请生成{num_ideas}个不同的论文选题想法：

{context}

【附加要求】
{additional_requirements if additional_requirements else "无特殊附加要求，按照课程特点自主发挥"}

请以JSON格式输出，格式如下：
{{
    "ideas": [
        {{
            "title": "论文标题",
            "angle": "切入角度",
            "core_argument": "核心论点",
            "significance": "研究意义",
            "materials": "可用材料",
            "outline": ["章节1", "章节2", "章节3", "章节4"]
        }}
    ]
}}"""

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ]
        
        for attempt in range(max_attempts):
            try:
                response = self.chat_completion(messages, temperature=0.8)
                # Extract JSON from response
                content = response
                if "```json" in content:
                    content = content.split("```json")[1].split("```")[0]
                elif "```" in content:
                    content = content.split("```")[1].split("```")[0]
                
                data = json.loads(content.strip())
                ideas = [Idea(**idea) for idea in data["ideas"]]
                
                self.log(f"成功生成 {len(ideas)} 个想法", style="green")
                return ideas
                
            except Exception as e:
                self.log(f"第 {attempt + 1} 次尝试失败: {e}", style="yellow")
                if attempt == max_attempts - 1:
                    raise
        
        return []


class IdeaReviewAgent(BaseAgent):
    """
    SubAgentB: Reviews ideas and decides if they meet requirements.
    对SubAgentA生成的想法进行评审，给出通过/不通过的判断。
    """
    
    def __init__(self, **kwargs):
        super().__init__(name="IdeaReview(B)", **kwargs)
    
    def review_idea(
        self,
        idea: Idea,
        course_config: CourseConfig,
        quality_requirements: str,
        user_profile: Optional[UserProfile] = None,
    ) -> Tuple[bool, str, Dict]:
        """
        Review a single idea.
        Returns: (is_approved, feedback, evaluation_details)
        """
        self.log(f"评审选题: {idea.title}", style="magenta")
        
        context = course_config.to_prompt_context(user_profile)
        
        system_prompt = f"""你是一位严格的学术论文评审专家，专门评审{course_config.name}课程论文选题。
你的任务是对论文选题进行严格评审，判断是否符合学术规范和要求。

{context}

评审标准：
1. 【切入角度】是否{course_config.topic_guidance}
2. 【主题聚焦】主题是否明确？避免过于宏大或分散
3. 【原创性】是否有独立思考？避免陈词滥调
4. 【可行性】在本科生能力范围内是否可完成？
5. 【学术价值】是否有研究意义？

输出要求：
- 明确给出"通过"或"不通过"的判断
- 提供详细的评审意见
- 指出优点和需要改进的地方
- 如果不通过，给出具体修改建议"""

        user_prompt = f"""请评审以下论文选题：

【课程信息】
{context}

【质量要求】
{quality_requirements}

【待评审选题】
标题：{idea.title}
切入角度：{idea.angle}
核心论点：{idea.core_argument}
研究意义：{idea.significance}
可用材料：{idea.materials}
论文大纲：
{chr(10).join(f"  {i+1}. {item}" for i, item in enumerate(idea.outline))}

请以JSON格式输出评审结果：
{{
    "decision": "通过" 或 "不通过",
    "score": 0-100的评分,
    "strengths": ["优点1", "优点2"],
    "weaknesses": ["不足1", "不足2"],
    "suggestions": "具体的修改建议",
    "feedback": "总体评价"
}}"""

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ]
        
        try:
            response = self.chat_completion(messages, temperature=0.5)
            
            # Extract JSON
            content = response
            if "```json" in content:
                content = content.split("```json")[1].split("```")[0]
            elif "```" in content:
                content = content.split("```")[1].split("```")[0]
            
            result = json.loads(content.strip())
            is_approved = result["decision"] == "通过"
            feedback = result["feedback"]
            
            # Display review result
            table = Table(title=f"评审结果: {idea.title}", show_header=False)
            table.add_row("评分", str(result["score"]))
            table.add_row("决定", result["decision"])
            table.add_row("优点", "\n".join(result["strengths"]))
            table.add_row("不足", "\n".join(result["weaknesses"]))
            console.print(table)
            
            return is_approved, feedback, result
            
        except Exception as e:
            self.log(f"评审过程出错: {e}", style="red")
            return False, f"评审失败: {e}", {}


class IdeaExplorationPipeline:
    """
    Part 1完整流程：循环迭代直到产生通过的选题
    """
    
    def __init__(
        self,
        generator: IdeaGeneratorAgent,
        reviewer: IdeaReviewAgent,
        max_rounds: int = 5,
    ):
        self.generator = generator
        self.reviewer = reviewer
        self.max_rounds = max_rounds
    
    def run(
        self,
        course_config: CourseConfig,
        quality_requirements: str,
        user_profile: Optional[UserProfile] = None,
        additional_requirements: str = "",
    ) -> Idea:
        """
        Run the idea exploration pipeline.
        循环：生成 -> 评审 -> (不通过则改进) -> 直到通过
        """
        user_info = f" | 作者: {user_profile.major}" if user_profile and user_profile.major else ""
        console.print(Panel(
            f"[bold cyan]Part 1: 选题探索阶段[/bold cyan]\n"
            f"课程: {course_config.name}{user_info}\n"
            f"SubAgentA 生成想法 -> SubAgentB 评审 -> 循环直到通过",
            border_style="cyan"
        ))
        
        current_ideas: List[Idea] = []
        rejected_feedback: List[str] = []
        
        for round_num in range(self.max_rounds):
            console.print(f"\n[bold]=== 第 {round_num + 1} 轮迭代 ===[/bold]")
            
            # Generate ideas (incorporating previous feedback)
            if current_ideas:
                # Re-generate with feedback
                console.print("[yellow]根据评审意见重新生成...[/yellow]")
                additional = additional_requirements + "\n\n之前被否决的反馈:\n" + "\n".join(rejected_feedback)
                current_ideas = self.generator.generate_ideas(
                    course_config=course_config,
                    user_profile=user_profile,
                    additional_requirements=additional,
                    num_ideas=3,
                )
            else:
                current_ideas = self.generator.generate_ideas(
                    course_config=course_config,
                    user_profile=user_profile,
                    additional_requirements=additional_requirements,
                    num_ideas=3,
                )
            
            # Review each idea
            for idea in current_ideas:
                is_approved, feedback, details = self.reviewer.review_idea(
                    idea=idea,
                    course_config=course_config,
                    quality_requirements=quality_requirements,
                    user_profile=user_profile,
                )
                
                if is_approved:
                    console.print(Panel(
                        f"[bold green]✓ 选题通过评审！[/bold green]\n\n"
                        f"标题: {idea.title}\n"
                        f"评分: {details.get('score', 'N/A')}",
                        border_style="green"
                    ))
                    return idea
                else:
                    rejected_feedback.append(f"'{idea.title}': {feedback}")
        
        # If we exit the loop without approval, return the best one
        console.print("[yellow]警告: 达到最大迭代次数，返回最后一个想法[/yellow]")
        return current_ideas[0] if current_ideas else None
