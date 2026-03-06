#!/usr/bin/env python3
"""
政治课论文自动生成器 - Main Entry Point

支持课程类型: 史纲/马原/毛概/思修/形策/custom

三层架构:
1. Part 1: 选题探索层 (IdeaExplorationPipeline)
   - SubAgentA (IdeaGenerator): 生成多个选题想法
   - SubAgentB (IdeaReview): 评审选题，循环直到通过

2. Part 2: 文章撰写层 (WritingPipeline)
   - WriterAgent: 撰写初稿
   - RefinementAgent: 多轮Refine优化

3. Part 3: 格式输出层 (DocxGenerator)
   - 生成符合格式要求的DOCX文件
"""

import os
import sys
import argparse
from typing import Optional
from datetime import datetime

from rich.console import Console
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.table import Table

from config import Config, list_available_courses, CourseConfig
from agents import (
    IdeaGeneratorAgent,
    IdeaReviewAgent,
    WriterAgent,
    RefinementAgent,
    WritingPipeline,
    DocxGenerator,
    InteractiveSelector,
    InteractiveIdeaPipeline,
)
from utils import save_intermediate_result

console = Console()


def print_banner():
    """Print application banner."""
    console.print(Panel("""
[bold cyan]政治课论文自动生成器[/bold cyan]
[dim]基于Multi-Agent架构的智能论文生成系统[/dim]

架构:
  [green]Part 1[/green] → 选题探索 (SubAgentA ↔ SubAgentB)
  [green]Part 2[/green] → 文章撰写 (初稿 + Refine优化)
  [green]Part 3[/green] → 格式输出 (DOCX生成)
""", border_style="cyan", title="Political Paper Agent v0.1.0"))


def print_courses():
    """Print available course types."""
    courses = list_available_courses()
    table = Table(title="支持的课程类型", show_header=True)
    table.add_column("代码", style="cyan")
    table.add_column("课程名称", style="green")
    
    for code, name in courses.items():
        table.add_row(code, name)
    
    table.add_row("custom", "自定义课程（需额外配置）")
    console.print(table)


def create_agents(config: Config):
    """Create all agent instances."""
    common_kwargs = {
        "api_key": config.openai_api_key,
        "base_url": config.openai_base_url,
        "model": config.model,
        "temperature": config.temperature,
    }
    
    # Part 1 Agents
    idea_generator = IdeaGeneratorAgent(**common_kwargs)
    idea_reviewer = IdeaReviewAgent(**common_kwargs)
    
    # Part 2 Agents
    writer = WriterAgent(**common_kwargs)
    refiner = RefinementAgent(**common_kwargs)
    
    # Part 3 Agent
    docx_generator = DocxGenerator(**common_kwargs)
    
    return idea_generator, idea_reviewer, writer, refiner, docx_generator


def run_pipeline(
    course_config: CourseConfig,
    topic_requirements: str,
    quality_requirements: str,
    config: Config,
    author_name: Optional[str] = None,
    student_id: Optional[str] = None,
    save_intermediates: bool = True,
) -> str:
    """
    Run the complete paper generation pipeline.
    
    Returns:
        Path to the generated DOCX file
    """
    print_banner()
    
    # Show course and user info
    user_info_text = ""
    if config.user_profile and config.user_profile.major:
        user_info_text = f"\n[bold]作者背景:[/bold] {config.user_profile.major}"
        if config.user_profile.interests:
            user_info_text += f" | 兴趣: {', '.join(config.user_profile.interests[:3])}"
    
    console.print(Panel(
        f"[bold]当前课程:[/bold] {course_config.name}\n"
        f"[bold]研究领域:[/bold] {course_config.domain}\n"
        f"[bold]写作风格:[/bold] {course_config.writing_style}"
        f"{user_info_text}",
        border_style="blue",
        title="配置信息"
    ))
    
    # Create agents
    with console.status("[cyan]初始化Agents...[/cyan]"):
        (
            idea_generator,
            idea_reviewer,
            writer,
            refiner,
            docx_generator,
        ) = create_agents(config)
    
    # Create pipelines (使用交互式选题流程)
    selector = InteractiveSelector(review_mode=config.review_mode)
    idea_pipeline = InteractiveIdeaPipeline(
        generator=idea_generator,
        reviewer=idea_reviewer,
        selector=selector,
        max_rounds=config.max_idea_rounds,
        review_mode=config.review_mode,
    )
    
    writing_pipeline = WritingPipeline(
        writer=writer,
        refiner=refiner,
        max_refinement_rounds=config.max_refinement_rounds,
    )
    
    # ==================== Part 1: Idea Exploration ====================
    console.print("\n" + "=" * 60)
    idea = idea_pipeline.run(
        course_config=course_config,
        quality_requirements=quality_requirements,
        user_profile=config.user_profile,
    )
    
    if save_intermediates:
        idea_path = save_intermediate_result(
            data=idea.to_dict(),
            stage="01_idea",
            output_dir=config.output_dir,
        )
        console.print(f"[dim]选题已保存: {idea_path}[/dim]")
    
    # ==================== Part 2: Writing ====================
    console.print("\n" + "=" * 60)
    draft = writing_pipeline.run(
        idea=idea,
        course_config=course_config,
        quality_requirements=quality_requirements,
        user_profile=config.user_profile,
        min_words=config.min_word_count,
        max_words=config.max_word_count,
    )
    
    if save_intermediates:
        draft_path = save_intermediate_result(
            data={
                "title": draft.title,
                "subtitle": draft.subtitle,
                "abstract": draft.abstract,
                "keywords": draft.keywords,
                "introduction": draft.introduction,
                "sections": draft.sections,
                "conclusion": draft.conclusion,
                "footnotes": draft.footnotes,
                "references": draft.references,
                "word_count": draft.word_count,
            },
            stage="02_draft",
            output_dir=config.output_dir,
        )
        console.print(f"[dim]初稿已保存: {draft_path}[/dim]")
    
    # ==================== Part 3: DOCX Generation ====================
    console.print("\n" + "=" * 60)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    safe_title = "".join(c if c.isalnum() else "_" for c in draft.title[:20])
    output_filename = f"政治课论文_{course_config.name}_{safe_title}_{timestamp}.docx"
    output_path = os.path.join(config.output_dir, output_filename)
    
    docx_path = docx_generator.generate(
        draft=draft,
        output_path=output_path,
        author_name=author_name,
        student_id=student_id,
    )
    
    # ==================== Summary ====================
    console.print("\n" + "=" * 60)
    console.print(Panel(f"""
[bold green]✓ 论文生成完成！[/bold green]

[bold]课程:[/bold] {course_config.name}
[bold]选题:[/bold] {idea.title}
[bold]字数:[/bold] {draft.word_count} 字
[bold]关键词:[/bold] {'; '.join(draft.keywords)}

[bold]输出文件:[/bold]
  DOCX: {docx_path}
""", border_style="green", title="完成"))
    
    return docx_path


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="政治课论文自动生成器",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
环境变量:
  OPENAI_API_KEY    API密钥 (必需)
  OPENAI_BASE_URL   API基础URL (可选，默认Kimi)
  MODEL             模型名称 (默认: kimi-latest)
  COURSE_TYPE       课程类型 (默认: 史纲)
  REVIEW_MODE       审查模式: manual(人工) 或 auto(AI自动) (默认: manual)

支持的课程类型:
  史纲    - 中国近现代史纲要
  马原    - 马克思主义基本原理
  毛概    - 毛泽东思想和中国特色社会主义理论体系概论
  思修    - 思想道德与法治
  形策    - 形势与政策
  custom  - 自定义课程

示例:
  # 查看支持的课程
  python main.py --list-courses
  
  # 生成马原论文
  python main.py --course 马原 --author "张三" --student-id "2024001"
  
  # 生成形策论文，关注时事热点
  python main.py --course 形策 --max-words 4000
  
  # 使用自定义要求
  python main.py --course 史纲 --topic-file my_topic.md
  
  # 使用AI自动审查模式（无需交互）
  python main.py --course 史纲 --auto-review
        """
    )
    
    parser.add_argument(
        "--course",
        default=os.getenv("COURSE_TYPE", "史纲"),
        help="课程类型 (默认: 史纲)",
    )
    parser.add_argument(
        "--list-courses",
        action="store_true",
        help="列出支持的课程类型",
    )
    parser.add_argument(
        "--topic-file",
        default=None,
        help="自定义选题要求文件路径 (覆盖默认配置)",
    )
    parser.add_argument(
        "--quality-file",
        default=None,
        help="自定义质量要求文件路径 (覆盖默认配置)",
    )
    parser.add_argument(
        "--author",
        default=None,
        help="作者姓名",
    )
    parser.add_argument(
        "--student-id",
        default=None,
        help="学号",
    )
    parser.add_argument(
        "--output-dir",
        default="output",
        help="输出目录 (默认: output)",
    )
    parser.add_argument(
        "--max-words",
        type=int,
        default=6000,
        help="最大字数限制 (默认: 6000)",
    )
    parser.add_argument(
        "--no-intermediates",
        action="store_true",
        help="不保存中间结果",
    )
    parser.add_argument(
        "--auto-review",
        action="store_true",
        help="使用AI自动审查模式（不交互，自动选择最佳选题）",
    )
    
    args = parser.parse_args()
    
    # List courses if requested
    if args.list_courses:
        print_courses()
        return
    
    # Load configuration
    try:
        config = Config.from_env()
        config.output_dir = args.output_dir
        config.max_word_count = args.max_words
        config.course_type = args.course
        # 命令行参数覆盖环境变量
        if args.auto_review:
            config.review_mode = "auto"
        config.ensure_initialized()
        config.validate()
    except ValueError as e:
        console.print(f"[red]配置错误: {e}[/red]")
        console.print("请设置 OPENAI_API_KEY 环境变量")
        sys.exit(1)
    
    # Get requirements
    topic_requirements = config.get_topic_requirements(args.topic_file)
    quality_requirements = config.get_quality_requirements(args.quality_file)
    
    # Run pipeline
    try:
        output_path = run_pipeline(
            course_config=config.course_config,
            topic_requirements=topic_requirements,
            quality_requirements=quality_requirements,
            config=config,
            author_name=args.author,
            student_id=args.student_id,
            save_intermediates=not args.no_intermediates,
        )
        console.print(f"\n[green]论文已生成: {output_path}[/green]")
        
    except KeyboardInterrupt:
        console.print("\n[yellow]用户中断[/yellow]")
        sys.exit(0)
    except Exception as e:
        console.print(f"\n[red]生成失败: {e}[/red]")
        import traceback
        console.print(traceback.format_exc())
        sys.exit(1)


if __name__ == "__main__":
    main()
