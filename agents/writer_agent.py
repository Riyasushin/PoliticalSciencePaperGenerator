"""Part 2: Writing Layer - Refine-form Agent for multiple revisions."""

import json
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
from enum import Enum

from .base_agent import BaseAgent, console
from .idea_agent import Idea
from config import CourseConfig, UserProfile
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn


class RefinementType(Enum):
    """Types of refinement to apply."""
    CONTENT = "content"      # 内容深化
    STRUCTURE = "structure"  # 结构调整
    LANGUAGE = "language"    # 语言润色
    ARGUMENT = "argument"    # 论证加强
    EVIDENCE = "evidence"    # 史料/论据补充


@dataclass
class PaperDraft:
    """Represents a paper draft."""
    title: str
    subtitle: Optional[str]
    abstract: str
    keywords: List[str]
    introduction: str
    sections: List[Dict[str, str]]  # [{"title": "", "content": ""}]
    conclusion: str
    footnotes: List[str]
    references: List[str]
    word_count: int


class WriterAgent(BaseAgent):
    """
    初稿撰写Agent：基于选题生成完整的论文初稿
    """
    
    def __init__(self, **kwargs):
        super().__init__(name="WriterAgent", **kwargs)
    
    def write_draft(
        self,
        idea: Idea,
        course_config: CourseConfig,
        quality_requirements: str,
        user_profile: Optional[UserProfile] = None,
        min_words: int = 2500,
        max_words: int = 6000,
    ) -> PaperDraft:
        """Generate the initial draft."""
        self.log("开始撰写论文初稿...", style="cyan")
        
        if user_profile:
            self.log(f"结合用户背景写作: {user_profile.major}", style="blue")
        
        context = course_config.to_prompt_context(user_profile)
        
        system_prompt = f"""你是一位专业的学术论文写作专家，擅长撰写{course_config.name}课程论文。

{context}

写作要求：
1. 严格遵循学术规范，主题明确，观点鲜明
2. 条理清晰，论证充分，写作规范，语言精炼
3. 必须包含：摘要(300字内)、关键词(3-5个)、起语段落、正文(分一二三四)、结论
4. 正文中要有引文注释（{course_config.citation_format}形式）
5. 文末要有参考文献
6. 字数要求：{min_words}-{max_words}字
7. 正文内容用5号宋体格式（纯文本即可，后续会处理格式）

写作风格：
- {course_config.writing_style}
- 有自己的独立思考和观点
- 避免空话套话，言之有物"""

        user_prompt = f"""请基于以下选题，撰写一篇完整的{course_config.name}课程论文：

{context}

【选题信息】
标题：{idea.title}
切入角度：{idea.angle}
核心论点：{idea.core_argument}
研究意义：{idea.significance}
可用材料：{idea.materials}
论文大纲：
{chr(10).join(f"  {i+1}. {item}" for i, item in enumerate(idea.outline))}

【质量要求】
{quality_requirements}

【输出格式】
请以JSON格式输出，包含以下字段：
{{
    "title": "主标题",
    "subtitle": "副标题（可选）",
    "abstract": "摘要，300字以内",
    "keywords": ["关键词1", "关键词2", "关键词3"],
    "introduction": "起语段落，交代研究背景、引出核心主题、阐述研究意义",
    "sections": [
        {{"title": "一、标题", "content": "内容..."}},
        {{"title": "二、标题", "content": "内容..."}},
        {{"title": "三、标题", "content": "内容..."}},
        {{"title": "四、标题", "content": "内容..."}}
    ],
    "conclusion": "结论段落",
    "footnotes": ["脚注1", "脚注2", ...],
    "references": ["参考文献1", "参考文献2", ...],
    "word_count": 字数统计
}}"""

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ]
        
        max_retries = 3
        for attempt in range(max_retries):
            try:
                response = self.chat_completion(
                    messages, 
                    temperature=0.7, 
                    max_tokens=12000  # 增加token限制
                )
                
                # Extract JSON
                content = response
                if "```json" in content:
                    content = content.split("```json")[1].split("```")[0]
                elif "```" in content:
                    content = content.split("```")[1].split("```")[0]
                
                content = content.strip()
                
                # 尝试修复常见的JSON截断问题
                content = self._fix_truncated_json(content)
                
                data = json.loads(content)
                
                draft = PaperDraft(
                    title=data["title"],
                    subtitle=data.get("subtitle"),
                    abstract=data["abstract"],
                    keywords=data["keywords"],
                    introduction=data["introduction"],
                    sections=data["sections"],
                    conclusion=data["conclusion"],
                    footnotes=data.get("footnotes", []),
                    references=data.get("references", []),
                    word_count=data.get("word_count", 0),
                )
                
                self.log(f"初稿完成，字数: {draft.word_count}", style="green")
                return draft
                
            except json.JSONDecodeError as e:
                self.log(f"JSON解析失败 (尝试 {attempt + 1}/{max_retries}): {e}", style="yellow")
                if attempt == max_retries - 1:
                    # 最后一次尝试，使用更激进的方式修复
                    try:
                        content = self._aggressive_json_fix(content)
                        data = json.loads(content)
                        draft = PaperDraft(
                            title=data["title"],
                            subtitle=data.get("subtitle"),
                            abstract=data["abstract"],
                            keywords=data["keywords"],
                            introduction=data["introduction"],
                            sections=data["sections"],
                            conclusion=data["conclusion"],
                            footnotes=data.get("footnotes", []),
                            references=data.get("references", []),
                            word_count=data.get("word_count", 0),
                        )
                        return draft
                    except Exception:
                        raise ValueError(f"无法解析AI返回的JSON内容，请重试。错误: {e}")
                # 继续重试
                continue
            except Exception as e:
                self.log(f"生成失败 (尝试 {attempt + 1}/{max_retries}): {e}", style="yellow")
                if attempt == max_retries - 1:
                    raise
                continue
    
    def _fix_truncated_json(self, content: str) -> str:
        """修复常见的JSON截断问题。"""
        # 1. 移除可能的末尾省略号
        if content.rstrip().endswith('...'):
            content = content.rstrip()[:-3]
        
        # 2. 检查字符串是否未闭合
        # 统计引号数量
        double_quotes = content.count('"')
        # 简单的启发式：如果引号数量是奇数，可能需要补全
        # 但这不总是准确的，所以下面会尝试补全结构
        
        # 3. 尝试补全常见的不完整结尾
        open_braces = content.count('{') - content.count('}')
        open_brackets = content.count('[') - content.count(']')
        
        # 添加缺失的闭合括号
        result = content
        while open_brackets > 0:
            result += "]"
            open_brackets -= 1
        while open_braces > 0:
            result += "}"
            open_braces -= 1
        
        # 4. 修复可能截断的字符串值（简单启发式）
        # 找到最后一个冒号，检查后面是否有未闭合的引号
        lines = result.split('\n')
        fixed_lines = []
        for line in lines:
            stripped = line.rstrip()
            # 如果行以冒号或引号结尾，可能需要处理
            if stripped.endswith('"') and stripped.count('"') % 2 == 0:
                # 偶数引号，可能完整
                fixed_lines.append(line)
            elif stripped.endswith(':') or stripped.endswith('"'):
                # 可能不完整的字符串，尝试修复
                if '"' in stripped and stripped.count('"') % 2 == 1:
                    # 奇数引号，补全
                    fixed_lines.append(line + '\",')
                else:
                    fixed_lines.append(line)
            elif stripped and not stripped.endswith((',', '}', ']')):
                # 行未正确结束
                if '"' in stripped:
                    fixed_lines.append(line + '",')
                else:
                    fixed_lines.append(line + ',')
            else:
                fixed_lines.append(line)
        
        return '\n'.join(fixed_lines)
    
    def _aggressive_json_fix(self, content: str) -> str:
        """更激进的JSON修复，作为最后手段。"""
        import re
        
        # 1. 提取所有看起来是JSON的部分
        # 尝试找到第一个 { 到最后一个 }
        start = content.find('{')
        end = content.rfind('}')
        if start >= 0 and end > start:
            content = content[start:end+1]
        
        # 2. 移除所有控制字符
        content = re.sub(r'[\x00-\x1f\x7f-\x9f]', '', content)
        
        # 3. 尝试修复未转义的引号
        # 这是一种简单的启发式，可能不完美
        lines = content.split('\n')
        result_lines = []
        for line in lines:
            # 简单的字符串修复
            if line.count('"') % 2 == 1:
                line = line + '"'
            result_lines.append(line)
        
        result = '\n'.join(result_lines)
        
        # 4. 确保基本结构存在
        if not result.endswith('}'):
            result += '}'
        
        return result


class RefinementAgent(BaseAgent):
    """
    精炼Agent：对论文进行多轮修改和优化
    支持不同类型的精炼：内容、结构、语言、论证、史料
    """
    
    def __init__(self, **kwargs):
        super().__init__(name="RefinementAgent", **kwargs)
        self.refinement_history: List[Dict] = []
    
    def analyze_draft(
        self,
        draft: PaperDraft,
        course_config: CourseConfig,
        user_profile: Optional[UserProfile] = None,
    ) -> Dict[str, List[str]]:
        """Analyze the draft and identify areas for improvement."""
        self.log("分析论文存在的问题...", style="yellow")
        
        context = course_config.to_prompt_context(user_profile)
        
        system_prompt = f"""你是一位严格的论文审阅专家，负责找出论文中的问题并提出改进建议。

{context}

请从以下维度进行分析：
1. 内容深度：是否有足够的{course_config.domain}支撑？分析是否深入？
2. 结构逻辑：章节之间逻辑是否连贯？结构是否合理？
3. 语言表达：是否精炼流畅？有无冗余？是否符合"{course_config.writing_style}"的风格？
4. 论证力度：论点是否有力？论据是否充分？
5. 学术规范：格式是否符合要求？{course_config.citation_format}是否规范？"""

        # Convert draft to text for analysis
        draft_text = self._draft_to_text(draft)
        
        user_prompt = f"""请对以下论文进行问题分析：

【论文内容】
{draft_text}

请以JSON格式输出分析结果：
{{
    "content_issues": ["问题1", "问题2"],
    "structure_issues": ["问题1", "问题2"],
    "language_issues": ["问题1", "问题2"],
    "argument_issues": ["问题1", "问题2"],
    "evidence_issues": ["问题1", "问题2"],
    "priority": ["最需要改进的方面", "次要改进方面"]
}}"""

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ]
        
        max_retries = 2
        for attempt in range(max_retries):
            try:
                response = self.chat_completion(messages, temperature=0.5, max_tokens=4000)
                
                # Extract JSON
                content = response
                if "```json" in content:
                    content = content.split("```json")[1].split("```")[0]
                elif "```" in content:
                    content = content.split("```")[1].split("```")[0]
                
                content = content.strip()
                
                # 尝试修复常见的JSON截断问题
                content = self._fix_truncated_json(content)
                
                return json.loads(content)
                
            except json.JSONDecodeError as e:
                self.log(f"分析JSON解析失败 (尝试 {attempt + 1}/{max_retries}): {e}", style="yellow")
                if attempt == max_retries - 1:
                    # 返回默认的分析结果
                    return {
                        "content_issues": [],
                        "structure_issues": [],
                        "language_issues": [],
                        "argument_issues": [],
                        "evidence_issues": [],
                        "priority": []
                    }
                continue
    
    def refine(
        self,
        draft: PaperDraft,
        course_config: CourseConfig,
        refinement_type: RefinementType,
        issues: List[str],
        user_profile: Optional[UserProfile] = None,
    ) -> PaperDraft:
        """Apply a specific type of refinement."""
        self.log(f"进行[{refinement_type.value}]层面的修改...", style="magenta")
        
        context = course_config.to_prompt_context(user_profile)
        
        refinement_prompts = {
            RefinementType.CONTENT: f"深化内容分析，增加{course_config.domain}的细节和深度解读",
            RefinementType.STRUCTURE: "优化章节结构，增强逻辑连贯性",
            RefinementType.LANGUAGE: f"润色语言表达，使之更加符合'{course_config.writing_style}'的风格",
            RefinementType.ARGUMENT: "加强论证力度，使论点更有说服力",
            RefinementType.EVIDENCE: f"补充{course_config.domain}相关的论据，增强学术可信度",
        }
        
        draft_text = self._draft_to_text(draft)
        
        system_prompt = f"""你是一位专业的论文修改专家。

{context}

任务：{refinement_prompts[refinement_type]}

修改原则：
1. 保持原文核心观点和主要内容不变
2. 针对性地改进指定方面的问题
3. 保持学术规范和格式要求
4. 输出完整的修改后论文"""

        user_prompt = f"""请对以下{course_config.name}课程论文进行【{refinement_type.value}】层面的修改：

{context}

【需要改进的问题】
{chr(10).join(f"- {issue}" for issue in issues)}

【原文】
{draft_text}

【输出要求】
请以JSON格式输出修改后的完整论文（保持原有结构）：
{{
    "title": "主标题",
    "subtitle": "副标题（可选）",
    "abstract": "摘要",
    "keywords": ["关键词1", "关键词2"],
    "introduction": "起语段落",
    "sections": [
        {{"title": "一、标题", "content": "内容..."}},
        ...
    ],
    "conclusion": "结论段落",
    "footnotes": ["脚注1", ...],
    "references": ["参考文献1", ...],
    "word_count": 字数统计,
    "changes_summary": "本次修改的主要内容"
}}"""

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ]
        
        max_retries = 2
        for attempt in range(max_retries):
            try:
                response = self.chat_completion(
                    messages, 
                    temperature=0.6, 
                    max_tokens=12000  # 增加token限制
                )
                
                # Extract JSON
                content = response
                if "```json" in content:
                    content = content.split("```json")[1].split("```")[0]
                elif "```" in content:
                    content = content.split("```")[1].split("```")[0]
                
                content = content.strip()
                
                # 尝试修复常见的JSON截断问题
                content = self._fix_truncated_json(content)
                
                data = json.loads(content)
                
                refined_draft = PaperDraft(
                    title=data["title"],
                    subtitle=data.get("subtitle"),
                    abstract=data["abstract"],
                    keywords=data["keywords"],
                    introduction=data["introduction"],
                    sections=data["sections"],
                    conclusion=data["conclusion"],
                    footnotes=data.get("footnotes", []),
                    references=data.get("references", []),
                    word_count=data.get("word_count", 0),
                )
                
                # Record refinement
                self.refinement_history.append({
                    "type": refinement_type.value,
                    "issues": issues,
                    "changes": data.get("changes_summary", ""),
                })
                
                self.log(f"修改完成，新字数: {refined_draft.word_count}", style="green")
                return refined_draft
                
            except json.JSONDecodeError as e:
                self.log(f"JSON解析失败 (尝试 {attempt + 1}/{max_retries}): {e}", style="yellow")
                if attempt == max_retries - 1:
                    raise ValueError(f"Refine阶段无法解析AI返回的JSON内容: {e}")
                continue
            except Exception as e:
                self.log(f"Refine失败 (尝试 {attempt + 1}/{max_retries}): {e}", style="yellow")
                if attempt == max_retries - 1:
                    raise
                continue
    
    def _fix_truncated_json(self, content: str) -> str:
        """修复常见的JSON截断问题（与WriterAgent相同的实现）."""
        # 1. 移除可能的末尾省略号
        if content.rstrip().endswith('...'):
            content = content.rstrip()[:-3]
        
        # 2. 尝试补全常见的不完整结尾
        open_braces = content.count('{') - content.count('}')
        open_brackets = content.count('[') - content.count(']')
        
        # 添加缺失的闭合括号
        result = content
        while open_brackets > 0:
            result += "]"
            open_brackets -= 1
        while open_braces > 0:
            result += "}"
            open_braces -= 1
        
        return result
    
    def _draft_to_text(self, draft: PaperDraft) -> str:
        """Convert draft to text format."""
        text = f"""标题：{draft.title}
{"副标题：" + draft.subtitle if draft.subtitle else ""}

摘要：{draft.abstract}

关键词：{"; ".join(draft.keywords)}

引言：{draft.introduction}

"""
        for section in draft.sections:
            text += f"\n{section['title']}\n{section['content']}\n"
        
        text += f"\n结论\n{draft.conclusion}\n"
        
        if draft.footnotes:
            text += "\n脚注：\n" + "\n".join(draft.footnotes)
        
        if draft.references:
            text += "\n参考文献：\n" + "\n".join(draft.references)
        
        return text


class WritingPipeline:
    """
    Part 2完整流程：初稿撰写 + 多轮Refine修改
    """
    
    def __init__(
        self,
        writer: WriterAgent,
        refiner: RefinementAgent,
        max_refinement_rounds: int = 3,
    ):
        self.writer = writer
        self.refiner = refiner
        self.max_refinement_rounds = max_refinement_rounds
    
    def run(
        self,
        idea: Idea,
        course_config: CourseConfig,
        quality_requirements: str,
        user_profile: Optional[UserProfile] = None,
        min_words: int = 2500,
        max_words: int = 6000,
    ) -> PaperDraft:
        """
        Run the writing pipeline.
        流程：撰写初稿 -> 分析问题 -> 多轮Refine -> 终稿
        """
        user_info = f" | 作者背景: {user_profile.major}" if user_profile and user_profile.major else ""
        console.print(Panel(
            f"[bold cyan]Part 2: 文章撰写阶段[/bold cyan]\n"
            f"课程: {course_config.name}{user_info}\n"
            f"初稿撰写 -> 问题分析 -> 多轮Refine优化",
            border_style="cyan"
        ))
        
        # Step 1: Write initial draft
        draft = self.writer.write_draft(
            idea=idea,
            course_config=course_config,
            quality_requirements=quality_requirements,
            user_profile=user_profile,
            min_words=min_words,
            max_words=max_words,
        )
        
        # Step 2: Analyze and refine
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console,
        ) as progress:
            
            for round_num in range(self.max_refinement_rounds):
                task = progress.add_task(f"第 {round_num + 1} 轮优化...", total=None)
                
                # Analyze current draft
                issues = self.refiner.analyze_draft(draft, course_config, user_profile)
                
                # Check if there are critical issues
                has_critical = any(
                    len(issues.get(f"{t.value}_issues", [])) > 0
                    for t in [RefinementType.CONTENT, RefinementType.ARGUMENT, RefinementType.EVIDENCE]
                )
                
                if not has_critical and round_num > 0:
                    console.print("[green]论文质量已达到要求，提前结束优化[/green]")
                    break
                
                # Check if we should skip refinement (e.g., due to content filter)
                if not has_critical and round_num >= 2:
                    console.print("[green]已完成基础优化，跳过进一步修改[/green]")
                    break
                
                # Select refinement type based on priority
                priority = issues.get("priority", [])
                type_map = {
                    "内容": RefinementType.CONTENT,
                    "结构": RefinementType.STRUCTURE,
                    "语言": RefinementType.LANGUAGE,
                    "论证": RefinementType.ARGUMENT,
                    "史料": RefinementType.EVIDENCE,
                    "论据": RefinementType.EVIDENCE,
                }
                
                selected_type = RefinementType.CONTENT  # default
                for p in priority:
                    for key, rtype in type_map.items():
                        if key in p:
                            selected_type = rtype
                            break
                    else:
                        continue
                    break
                
                # Get issues for selected type
                type_issues = issues.get(f"{selected_type.value}_issues", [])
                if not type_issues:
                    type_issues = ["整体优化"]
                
                # Apply refinement with retry
                max_retries = 2
                for retry in range(max_retries + 1):
                    try:
                        draft = self.refiner.refine(
                            draft, course_config, selected_type, type_issues, user_profile
                        )
                        break  # 成功则跳出重试循环
                    except Exception as e:
                        if retry < max_retries:
                            console.print(f"[yellow]Refine失败，第{retry + 1}次重试...[/yellow]")
                            # 简化问题描述后重试
                            type_issues = ["整体优化和润色"]
                        else:
                            console.print(f"[yellow]Refine优化失败: {e}[/yellow]")
                            console.print("[yellow]直接使用当前版本继续...[/yellow]")
                            # 如果refine失败，继续用当前draft
                            break
                
                progress.update(task, completed=True)
        
        console.print(Panel(
            f"[bold green]✓ 论文撰写完成！[/bold green]\n"
            f"最终字数: {draft.word_count}",
            border_style="green"
        ))
        
        return draft
