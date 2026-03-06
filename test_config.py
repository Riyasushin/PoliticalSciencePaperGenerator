#!/usr/bin/env python3
"""测试配置系统是否正常工作."""

from config import Config, list_available_courses, DEFAULT_COURSES
from rich.console import Console
from rich.table import Table

console = Console()


def test_course_configs():
    """测试所有预设课程配置."""
    console.print("\n[bold cyan]测试课程配置[/bold cyan]")
    
    table = Table(show_header=True)
    table.add_column("代码", style="cyan")
    table.add_column("名称", style="green")
    table.add_column("领域", style="yellow")
    table.add_column("写作风格", style="magenta")
    
    for code, course in DEFAULT_COURSES.items():
        if code == "custom":
            continue
        table.add_row(
            code,
            course.name,
            course.domain,
            course.writing_style[:20] + "..."
        )
    
    console.print(table)
    
    # 测试生成prompt context
    console.print("\n[bold]史纲课程Prompt示例:[/bold]")
    console.print(DEFAULT_COURSES["史纲"].to_prompt_context())


def test_config_loading():
    """测试配置加载."""
    console.print("\n[bold cyan]测试配置加载[/bold cyan]")
    
    # 测试不同课程类型的配置获取
    for course_type in ["史纲", "马原", "毛概", "思修", "形策"]:
        config = Config(course_type=course_type)
        course_config = config.get_course_config()
        console.print(f"✓ {course_type}: {course_config.name}")


def test_requirements_generation():
    """测试要求生成."""
    console.print("\n[bold cyan]测试要求生成[/bold cyan]")
    
    config = Config(course_type="马原")
    config.course_config = config.get_course_config()
    
    topic_req = config.get_topic_requirements()
    console.print("\n[dim]马原选题要求 (前200字):[/dim]")
    console.print(topic_req[:200] + "...")
    
    quality_req = config.get_quality_requirements()
    console.print("\n[dim]马原质量要求 (前200字):[/dim]")
    console.print(quality_req[:200] + "...")


if __name__ == "__main__":
    console.print("[bold green]政治课论文生成器 - 配置系统测试[/bold green]")
    
    test_course_configs()
    test_config_loading()
    test_requirements_generation()
    
    console.print("\n[bold green]✓ 所有测试通过！[/bold green]")
