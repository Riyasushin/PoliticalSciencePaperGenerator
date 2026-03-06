#!/usr/bin/env python3
"""测试用户背景画像功能."""

from config import Config, DEFAULT_COURSES, UserProfile
from rich.console import Console
from rich.panel import Panel

console = Console()


def test_default_user_profile():
    """测试默认用户背景（计算机/理工科）."""
    console.print("\n[bold cyan]测试默认用户背景[/bold cyan]")
    
    config = Config(course_type="史纲")
    config.ensure_initialized()
    
    console.print(Panel(
        f"[bold]专业:[/bold] {config.user_profile.major}\n"
        f"[bold]学术背景:[/bold] {config.user_profile.academic_background}\n"
        f"[bold]兴趣领域:[/bold] {', '.join(config.user_profile.interests)}\n"
        f"[bold]偏好角度数量:[/bold] {len(config.user_profile.preferred_angles)}",
        title="默认用户画像",
        border_style="green"
    ))
    
    console.print("\n[bold]偏好的切入角度:[/bold]")
    for angle in config.user_profile.preferred_angles:
        console.print(f"  • {angle}")


def test_user_profile_in_prompt():
    """测试用户背景在Prompt中的呈现."""
    console.print("\n[bold cyan]测试用户背景在Prompt中的呈现[/bold cyan]")
    
    config = Config(course_type="史纲")
    config.ensure_initialized()
    
    # 获取包含用户背景的完整prompt
    context = config.course_config.to_prompt_context(config.user_profile)
    
    console.print("\n[dim]生成的Prompt（节选）:[/dim]")
    # 只显示包含用户背景的部分
    lines = context.split('\n')
    in_user_section = False
    for line in lines:
        if '作者背景信息' in line or '写作偏好说明' in line:
            in_user_section = True
        if in_user_section:
            console.print(line)
        if in_user_section and line.strip() == '' and '写作偏好说明' not in line:
            break


def test_custom_user_profile():
    """测试自定义用户背景."""
    console.print("\n[bold cyan]测试自定义用户背景[/bold cyan]")
    
    import os
    
    # 模拟设置环境变量
    os.environ["USER_MAJOR"] = "人工智能"
    os.environ["USER_BACKGROUND"] = "交叉学科"
    os.environ["USER_INTERESTS"] = "深度学习,自然语言处理,知识图谱"
    os.environ["USER_ANGLES"] = "AI技术在历史文献数字化中的应用,智能信息检索在史学研究中的实践"
    
    config = Config.from_env()
    
    console.print(Panel(
        f"[bold]专业:[/bold] {config.user_profile.major}\n"
        f"[bold]学术背景:[/bold] {config.user_profile.academic_background}\n"
        f"[bold]兴趣:[/bold] {', '.join(config.user_profile.interests)}\n"
        f"[bold]自定义角度:[/bold] {', '.join(config.user_profile.preferred_angles)}",
        title="自定义用户画像",
        border_style="yellow"
    ))
    
    # 清理环境变量
    for key in ["USER_MAJOR", "USER_BACKGROUND", "USER_INTERESTS", "USER_ANGLES"]:
        del os.environ[key]


def test_different_courses_with_user_profile():
    """测试不同课程类型下的用户背景应用."""
    console.print("\n[bold cyan]测试不同课程下的背景融合[/bold cyan]")
    
    user_profile = UserProfile(
        major="计算机科学与技术",
        academic_background="理工科",
        interests=["信息技术", "数学建模"],
        preferred_angles=["技术视角的历史分析"],
    )
    
    for course_type in ["史纲", "马原", "形策"]:
        course = DEFAULT_COURSES[course_type]
        
        # 获取角度示例数量
        base_angles = len(course.angle_examples)
        user_angles = len(user_profile.preferred_angles)
        total_angles = base_angles + user_angles
        
        console.print(f"  • {course.name}: 基础角度{base_angles}个 + 用户角度{user_angles}个 = 总共{total_angles}个")


if __name__ == "__main__":
    console.print("[bold green]政治课论文生成器 - 用户背景画像测试[/bold green]")
    
    test_default_user_profile()
    test_user_profile_in_prompt()
    test_custom_user_profile()
    test_different_courses_with_user_profile()
    
    console.print("\n[bold green]✓ 所有测试通过！[/bold green]")
    console.print("\n[dim]提示: 系统已预设计算机/理工科背景，会生成技术视角相关的选题[/dim]")
