"""Interactive selection for user to choose/feedback on ideas."""

from typing import List, Optional, Tuple
from dataclasses import dataclass

from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.prompt import Prompt, IntPrompt, Confirm

from .idea_agent import Idea
from config import CourseConfig, UserProfile

console = Console()


@dataclass
class ReviewedIdea:
    """Idea with review result."""
    idea: Idea
    is_approved: bool
    score: int
    feedback: str
    strengths: List[str]
    weaknesses: List[str]


@dataclass
class UserChoice:
    """Represents user's choice."""
    action: str  # "accept", "reject_all", "custom"
    selected_index: Optional[int] = None  # 选择的idea索引
    feedback: str = ""  # 用户反馈
    custom_idea: Optional[Idea] = None  # 用户自定义idea


class InteractiveSelector:
    """
    交互式选题器：AI先筛选，通过的交给用户或AI自动选择
    
    支持两种模式：
    - manual: 人工审查，用户选择
    - auto: AI自动审查，自动选择最佳选题
    """
    
    def __init__(self, min_score: int = 80, review_mode: str = "manual"):
        self.name = "Selector"
        self.min_score = min_score  # 通过的最低分数
        self.review_mode = review_mode  # "manual" 或 "auto"
    
    def display_reviewed_ideas(self, reviewed_ideas: List[ReviewedIdea], course_config: CourseConfig):
        """Display AI评审后的选题（只显示通过的）."""
        passed = [r for r in reviewed_ideas if r.is_approved]
        rejected = [r for r in reviewed_ideas if not r.is_approved]
        
        console.print(Panel(
            f"[bold cyan]AI评审完成[/bold cyan]\n"
            f"课程: {course_config.name}\n"
            f"共 {len(reviewed_ideas)} 个选题 | 通过 {len(passed)} 个 | 淘汰 {len(rejected)} 个",
            border_style="cyan"
        ))
        
        if rejected:
            console.print(f"\n[dim]淘汰的选题（评分低于{self.min_score}）:[/dim]")
            for r in rejected:
                console.print(f"  [red]✗[/red] {r.idea.title} (评分: {r.score})")
        
        if not passed:
            console.print("\n[yellow]警告: 没有选题通过评审，建议重新生成[/yellow]")
            return
        
        console.print(f"\n[green]以下是通过AI评审的选题，请查看并选择:[/green]\n")
        
        for i, r in enumerate(passed, 1):
            idea = r.idea
            score_color = "green" if r.score >= 80 else "yellow"
            
            table = Table(title=f"选项 {i}: {idea.title}", show_header=False)
            table.add_column("属性", style="cyan", width=12)
            table.add_column("内容", style="white")
            
            table.add_row("切入角度", idea.angle)
            table.add_row("核心论点", idea.core_argument)
            table.add_row("研究意义", idea.significance)
            table.add_row("可用材料", idea.materials)
            table.add_row("论文大纲", "\n".join(f"  {j+1}. {item}" for j, item in enumerate(idea.outline)))
            table.add_row("AI评分", f"[{score_color}]{r.score}/100[/{score_color}]")
            table.add_row("AI评价", f"[dim]{r.feedback[:80]}...[/dim]")
            
            console.print(table)
            console.print()
    
    def get_user_choice(self, reviewed_ideas: List[ReviewedIdea]) -> UserChoice:
        """
        获取用户选择（只从通过的里面选）
        在 auto 模式下，自动选择最佳选题
        """
        passed = [r for r in reviewed_ideas if r.is_approved]
        
        # Auto mode: 自动选择最佳选题
        if self.review_mode == "auto":
            best = self.auto_select_best(reviewed_ideas)
            if best:
                passed_list = [r for r in reviewed_ideas if r.is_approved]
                if best in passed_list:
                    index = passed_list.index(best)
                else:
                    index = 0
                return UserChoice(
                    action="accept",
                    selected_index=index
                )
            else:
                # 没有可用选题，重新生成
                return UserChoice(
                    action="reject_all",
                    feedback="AI自动选择：当前没有合适的选题，请重新生成"
                )
        
        # Manual mode: 人工选择
        if not passed:
            # 没有通过的，只能重新生成或自定义
            console.print(Panel(
                "[yellow]本轮没有选题通过AI评审[/yellow]\n"
                "1. 重新生成一批选题\n"
                "2. 输入我自己的选题想法",
                border_style="yellow"
            ))
            
            choice = IntPrompt.ask("请选择", choices=["1", "2"], default=1)
            
            if choice == 1:
                feedback = Prompt.ask("请告诉AI你希望什么样的选题")
                return UserChoice(action="reject_all", feedback=feedback)
            else:
                return self._get_custom_idea()
        
        # 有通过的选题
        console.print(Panel(
            "[bold yellow]📋 请选择你的操作[/bold yellow]\n"
            f"1-{len(passed)}. 选择对应的选题并继续\n"
            f"{len(passed)+1}. 都不满意，重新生成\n"
            f"{len(passed)+2}. 输入我自己的选题想法",
            border_style="yellow"
        ))
        
        choices = [str(i) for i in range(1, len(passed) + 3)]
        choice = IntPrompt.ask("请选择", choices=choices, default=1)
        
        if 1 <= choice <= len(passed):
            # 选择了某个通过的选题
            return UserChoice(
                action="accept",
                selected_index=choice - 1
            )
        elif choice == len(passed) + 1:
            # 重新生成
            feedback = Prompt.ask("请告诉AI为什么这些选题不合适，或你希望什么样的选题")
            return UserChoice(action="reject_all", feedback=feedback)
        else:
            # 自定义选题
            return self._get_custom_idea()
    
    def _get_custom_idea(self) -> UserChoice:
        """获取用户自定义选题."""
        console.print("[yellow]请输入你自己的选题想法：[/yellow]")
        title = Prompt.ask("论文标题")
        angle = Prompt.ask("切入角度")
        core_argument = Prompt.ask("核心论点")
        significance = Prompt.ask("研究意义")
        materials = Prompt.ask("可用材料")
        
        console.print("请输入论文大纲（4个章节，每行一个）：")
        outline = []
        for i in range(4):
            item = Prompt.ask(f"章节 {i+1}")
            if item:
                outline.append(item)
        
        custom_idea = Idea(
            title=title,
            angle=angle,
            core_argument=core_argument,
            significance=significance,
            materials=materials,
            outline=outline if outline else ["一、引言", "二、分析", "三、论证", "四、结论"]
        )
        
        return UserChoice(
            action="custom",
            custom_idea=custom_idea
        )
    
    def confirm_selection(self, idea: Idea, review_info: Optional[ReviewedIdea] = None) -> bool:
        """Ask user to confirm the final selection."""
        # Auto mode: skip user confirmation
        if self.review_mode == "auto":
            score_text = f" (AI评分: {review_info.score}/100)" if review_info else ""
            console.print(Panel(
                f"[bold green]✓ AI自动选择选题[/bold green]\n\n"
                f"标题: {idea.title}\n"
                f"角度: {idea.angle}\n"
                f"核心论点: {idea.core_argument}"
                f"{score_text}",
                border_style="green"
            ))
            return True
        
        # Manual mode: ask user
        score_text = f"\nAI评分: {review_info.score}/100" if review_info else ""
        
        console.print(Panel(
            f"[bold green]最终选题确认[/bold green]\n\n"
            f"标题: {idea.title}\n"
            f"角度: {idea.angle}\n"
            f"核心论点: {idea.core_argument}"
            f"{score_text}",
            border_style="green"
        ))
        
        return Confirm.ask("确认使用这个选题？")
    
    def auto_select_best(self, reviewed_ideas: List[ReviewedIdea]) -> Optional[ReviewedIdea]:
        """
        AI自动选择最佳选题。
        优先选择通过评审的，如果没有则选择评分最高的。
        """
        if not reviewed_ideas:
            return None
        
        # 先找通过评审的
        passed = [r for r in reviewed_ideas if r.is_approved]
        if passed:
            # 按评分排序，选最高的
            best = max(passed, key=lambda x: x.score)
            console.print(f"[dim]AI从 {len(passed)} 个通过评审的选题中选择最佳: {best.idea.title} (评分: {best.score})[/dim]")
            return best
        
        # 没有通过的，选评分最高的
        best = max(reviewed_ideas, key=lambda x: x.score)
        console.print(f"[yellow]未找到通过评审的选题，AI选择评分最高的: {best.idea.title} (评分: {best.score})[/yellow]")
        return best


class InteractiveIdeaPipeline:
    """
    交互式选题流程：
    1. AI生成多个选题
    2. AI评审筛选（只保留合格的）
    3. 用户从通过的里面拍板选择（或AI自动选择）
    4. 支持多次打回重新生成，直到达到上限
    
    支持两种审查模式：
    - manual: 人工审查，用户交互选择
    - auto: AI自动审查，自动选择最佳选题
    """
    
    def __init__(
        self,
        generator,
        reviewer,
        selector: InteractiveSelector,
        max_rounds: int = 5,
        review_mode: str = "manual",
    ):
        self.generator = generator
        self.reviewer = reviewer
        self.selector = selector
        self.max_rounds = max_rounds  # 最大生成轮次（包括首次生成）
        self.review_mode = review_mode  # "manual" 或 "auto"
    
    def _display_status(self, current_round: int, total_rounds: int, history_feedback: list):
        """显示当前选题状态."""
        remaining = total_rounds - current_round
        
        if self.review_mode == "auto":
            # Auto mode: 简化显示
            if current_round == 1:
                status_text = f"[bold cyan]AI首次生成选题[/bold cyan]"
            elif remaining > 0:
                status_text = f"[bold yellow]AI第 {current_round} 轮生成[/bold yellow] | 还剩 {remaining} 次机会"
            else:
                status_text = f"[bold red]AI最后一次生成机会[/bold red]"
            
            if history_feedback:
                status_text += f"\n[dim]已尝试 {len(history_feedback)} 轮[/dim]"
        else:
            # Manual mode: 详细显示
            if current_round == 1:
                status_text = f"[bold cyan]首次生成选题[/bold cyan] | 最多可打回 {remaining} 次"
            elif remaining > 0:
                status_text = f"[bold yellow]第 {current_round} 轮生成[/bold yellow] | 还可打回 {remaining} 次"
            else:
                status_text = f"[bold red]最后一次生成机会[/bold red] | 本轮必须选择"
            
            if history_feedback:
                status_text += f"\n[dim]已累计打回 {len(history_feedback)} 次[/dim]"
        
        console.print(Panel(
            status_text,
            border_style="cyan" if remaining > 0 else "red"
        ))
    
    def run(
        self,
        course_config: CourseConfig,
        quality_requirements: str,
        user_profile: Optional[UserProfile] = None,
    ) -> Idea:
        """
        Run the interactive idea exploration pipeline.
        支持多次打回重新生成，直到达到最大轮次上限。
        """
        # 根据审查模式显示不同信息
        if self.review_mode == "auto":
            console.print(Panel(
                f"[bold cyan]Part 1: AI自动选题探索[/bold cyan]\n"
                f"课程: {course_config.name}\n"
                f"模式: [yellow]AI自动审查[/yellow] | 流程: AI生成 → AI评审 → AI自动选择\n"
                f"[dim]最多尝试 {self.max_rounds} 轮生成[/dim]",
                border_style="cyan"
            ))
        else:
            console.print(Panel(
                f"[bold cyan]Part 1: 交互式选题探索[/bold cyan]\n"
                f"课程: {course_config.name}\n"
                f"模式: [green]人工审查[/green] | 流程: AI生成 → AI评审筛选 → 用户拍板\n"
                f"[dim]最多允许打回 {self.max_rounds - 1} 次（共 {self.max_rounds} 轮生成）[/dim]",
                border_style="cyan"
            ))
        
        round_num = 0
        history_feedback = []
        last_reviewed_ideas = []  # 保存最后一轮的结果
        
        while round_num < self.max_rounds:
            round_num += 1
            
            # 显示当前状态
            self._display_status(round_num, self.max_rounds, history_feedback)
            
            # Step 1: AI生成多个选题
            additional = "\n".join(history_feedback) if history_feedback else ""
            ideas = self.generator.generate_ideas(
                course_config=course_config,
                user_profile=user_profile,
                additional_requirements=additional,
                num_ideas=3,
            )
            
            if not ideas:
                console.print("[red]生成失败，请重试[/red]")
                round_num -= 1  # 不消耗轮次
                continue
            
            # Step 2: AI评审所有选题
            console.print(f"\n[cyan]SubAgentB 正在评审 {len(ideas)} 个选题...[/cyan]")
            reviewed_ideas = []
            for idea in ideas:
                is_approved, feedback, details = self.reviewer.review_idea(
                    idea=idea,
                    course_config=course_config,
                    quality_requirements=quality_requirements,
                    user_profile=user_profile,
                )
                reviewed_ideas.append(ReviewedIdea(
                    idea=idea,
                    is_approved=is_approved,
                    score=details.get('score', 0),
                    feedback=feedback,
                    strengths=details.get('strengths', []),
                    weaknesses=details.get('weaknesses', []),
                ))
            
            last_reviewed_ideas = reviewed_ideas
            
            # Step 3: 显示评审结果（只显示通过的）
            self.selector.display_reviewed_ideas(reviewed_ideas, course_config)
            
            # Step 4: 获取用户选择（根据剩余次数调整选项）
            remaining_rounds = self.max_rounds - round_num
            choice = self._get_user_choice_with_limit(reviewed_ideas, remaining_rounds)
            
            if choice.action == "accept":
                # 用户接受某个通过的选题
                passed = [r for r in reviewed_ideas if r.is_approved]
                selected = passed[choice.selected_index]
                
                # 最终确认
                if self.selector.confirm_selection(selected.idea, selected):
                    console.print(Panel(
                        f"[bold green]✓ 选题已确定！[/bold green]\n\n"
                        f"标题: {selected.idea.title}\n"
                        f"AI评分: {selected.score}/100\n"
                        f"共经历 {round_num} 轮生成，打回 {len(history_feedback)} 次",
                        border_style="green"
                    ))
                    return selected.idea
                else:
                    # 用户未确认，如果还有剩余次数则继续
                    if remaining_rounds > 0:
                        history_feedback.append(f"用户曾考虑'{selected.idea.title}'但最终未确认")
                        console.print("[yellow]未确认选题，继续生成...[/yellow]")
                        continue
                    else:
                        # 没有剩余次数，必须选择
                        console.print("[red]已达到最大生成次数，必须使用当前选题[/red]")
                        return selected.idea
            
            elif choice.action == "reject_all":
                # 用户都不满意，重新生成（消耗一次打回机会）
                history_feedback.append(f"第{round_num}轮反馈: {choice.feedback}")
                if remaining_rounds > 0:
                    console.print(f"[yellow]已记录反馈，还有 {remaining_rounds} 次打回机会...[/yellow]")
                else:
                    console.print("[red]已用完所有打回机会，下一轮必须选择[/red]")
                continue
            
            elif choice.action == "custom":
                # 用户使用自定义选题
                custom_idea = choice.custom_idea
                
                if self.selector.confirm_selection(custom_idea):
                    console.print(Panel(
                        f"[bold green]✓ 自定义选题已确定！[/bold green]\n\n"
                        f"标题: {custom_idea.title}\n"
                        f"共经历 {round_num} 轮生成",
                        border_style="green"
                    ))
                    return custom_idea
                else:
                    # 未确认，如果还有剩余次数则继续
                    if remaining_rounds > 0:
                        history_feedback.append("用户自定义选题但未确认")
                        console.print("[yellow]未确认自定义选题，继续生成...[/yellow]")
                        continue
                    else:
                        console.print("[red]已达到最大生成次数，必须确认自定义选题[/red]")
                        return custom_idea
        
        # 达到最大轮次仍未确定，自动选择最佳选题
        return self._auto_select_best_idea(last_reviewed_ideas, self.max_rounds)
    
    def _get_user_choice_with_limit(
        self, 
        reviewed_ideas: List[ReviewedIdea], 
        remaining_rounds: int
    ) -> UserChoice:
        """
        获取用户选择，根据剩余次数调整选项提示。
        Auto模式下自动选择，Manual模式下交互选择。
        """
        passed = [r for r in reviewed_ideas if r.is_approved]
        
        # Auto mode: AI自动选择
        if self.review_mode == "auto":
            best = self.selector.auto_select_best(reviewed_ideas)
            if best:
                # 找到最佳选题在passed列表中的索引
                if best.is_approved:
                    index = passed.index(best)
                else:
                    index = 0
                
                console.print(f"[dim]AI自动选择: {best.idea.title} (评分: {best.score})[/dim]")
                return UserChoice(
                    action="accept",
                    selected_index=index
                )
            else:
                # 没有可用选题，需要重新生成
                if remaining_rounds > 0:
                    return UserChoice(
                        action="reject_all",
                        feedback="AI自动选择：当前无合适选题，重新生成"
                    )
                else:
                    # 没有剩余次数，强制使用最佳选题
                    best = max(reviewed_ideas, key=lambda x: x.score)
                    return UserChoice(action="accept", selected_index=0)
        
        # Manual mode: 人工选择
        # 根据剩余次数显示不同的提示
        if remaining_rounds > 0:
            reject_text = f"{len(passed)+1}. 都不满意，打回重新生成（还剩 {remaining_rounds} 次机会）"
        else:
            reject_text = f"{len(passed)+1}. [dim]打回重新生成（次数已用完）[/dim]"
        
        if not passed:
            # 没有通过的选题
            if remaining_rounds > 0:
                console.print(Panel(
                    f"[yellow]本轮没有选题通过AI评审[/yellow]\n"
                    f"1. 打回重新生成（还剩 {remaining_rounds} 次机会）\n"
                    f"2. 输入我自己的选题想法",
                    border_style="yellow"
                ))
            else:
                console.print(Panel(
                    f"[red]本轮没有选题通过AI评审，且打回次数已用完[/red]\n"
                    f"1. 输入我自己的选题想法\n"
                    f"2. 强制使用最佳选题继续",
                    border_style="red"
                ))
            
            if remaining_rounds > 0:
                choices = ["1", "2"]
                choice = IntPrompt.ask("请选择", choices=choices, default=1)
            else:
                choices = ["1", "2"]
                choice = IntPrompt.ask("请选择", choices=choices, default=1)
                if choice == 1:
                    return self._get_custom_idea()
                else:
                    # 强制使用最佳选题
                    best = max(reviewed_ideas, key=lambda x: x.score)
                    return UserChoice(action="accept", selected_index=0)
            
            if choice == 1:
                feedback = Prompt.ask("请告诉AI你希望什么样的选题")
                return UserChoice(action="reject_all", feedback=feedback)
            else:
                return self._get_custom_idea()
        
        # 有通过的选题
        console.print(Panel(
            f"[bold yellow]📋 请选择你的操作[/bold yellow]\n"
            f"1-{len(passed)}. 选择对应的选题并继续\n"
            f"{reject_text}\n"
            f"{len(passed)+2}. 输入我自己的选题想法",
            border_style="yellow"
        ))
        
        choices = [str(i) for i in range(1, len(passed) + 3)]
        choice = IntPrompt.ask("请选择", choices=choices, default=1)
        
        if 1 <= choice <= len(passed):
            # 选择了某个通过的选题
            return UserChoice(
                action="accept",
                selected_index=choice - 1
            )
        elif choice == len(passed) + 1:
            # 重新生成
            if remaining_rounds <= 0:
                console.print("[red]打回次数已用完，不能重新生成[/red]")
                # 强制用户选择
                return self._force_user_to_choose(passed)
            feedback = Prompt.ask("请告诉AI为什么这些选题不合适，或你希望什么样的选题")
            return UserChoice(action="reject_all", feedback=feedback)
        else:
            # 自定义选题
            return self._get_custom_idea()
    
    def _force_user_to_choose(self, passed: List[ReviewedIdea]) -> UserChoice:
        """当打回次数用完时，强制用户选择一个选题。"""
        console.print(Panel(
            f"[bold red]⚠️ 打回次数已用完，必须从以下选题中选择一个：[/bold red]",
            border_style="red"
        ))
        
        for i, r in enumerate(passed, 1):
            console.print(f"  {i}. {r.idea.title} (评分: {r.score})")
        
        choices = [str(i) for i in range(1, len(passed) + 1)]
        choice = IntPrompt.ask("请选择", choices=choices, default=1)
        
        return UserChoice(
            action="accept",
            selected_index=choice - 1
        )
    
    def _get_custom_idea(self) -> UserChoice:
        """获取用户自定义选题（与InteractiveSelector一致）."""
        console.print("[yellow]请输入你自己的选题想法：[/yellow]")
        title = Prompt.ask("论文标题")
        angle = Prompt.ask("切入角度")
        core_argument = Prompt.ask("核心论点")
        significance = Prompt.ask("研究意义")
        materials = Prompt.ask("可用材料")
        
        console.print("请输入论文大纲（4个章节，每行一个）：")
        outline = []
        for i in range(4):
            item = Prompt.ask(f"章节 {i+1}")
            if item:
                outline.append(item)
        
        from .idea_agent import Idea
        custom_idea = Idea(
            title=title,
            angle=angle,
            core_argument=core_argument,
            significance=significance,
            materials=materials,
            outline=outline if outline else ["一、引言", "二、分析", "三、论证", "四、结论"]
        )
        
        return UserChoice(
            action="custom",
            custom_idea=custom_idea
        )
    
    def _auto_select_best_idea(self, reviewed_ideas: List[ReviewedIdea], max_rounds: int) -> 'Idea':
        """
        当达到最大轮次仍未确定时，自动选择最佳选题。
        优先选择通过评审的，如果没有则选择评分最高的。
        """
        console.print(Panel(
            f"[bold yellow]⚠️ 已达到最大生成次数（{max_rounds}轮）[/bold yellow]\n"
            f"系统将自动为您选择最佳选题",
            border_style="yellow"
        ))
        
        if not reviewed_ideas:
            raise ValueError("没有可用的选题")
        
        # 先找通过评审的
        passed = [r for r in reviewed_ideas if r.is_approved]
        if passed:
            # 按评分排序，选最高的
            best = max(passed, key=lambda x: x.score)
            console.print(Panel(
                f"[bold green]✓ 自动选择通过评审的最佳选题[/bold green]\n\n"
                f"标题: {best.idea.title}\n"
                f"AI评分: {best.score}/100",
                border_style="green"
            ))
            return best.idea
        
        # 没有通过的，选评分最高的
        best = max(reviewed_ideas, key=lambda x: x.score)
        console.print(Panel(
            f"[bold yellow]! 未找到通过评审的选题，选择评分最高的[/bold yellow]\n\n"
            f"标题: {best.idea.title}\n"
            f"AI评分: {best.score}/100",
            border_style="yellow"
        ))
        return best.idea
