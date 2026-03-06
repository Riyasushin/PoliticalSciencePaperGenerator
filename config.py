"""Configuration for the Political Paper Agent."""

import os
from typing import Optional, Dict, Any
from dataclasses import dataclass, field
import json

# Load .env file if exists
from dotenv import load_dotenv
load_dotenv()


@dataclass
class UserProfile:
    """User background profile for personalized paper generation."""
    
    major: str = ""                          # 专业（如：计算机科学）
    academic_background: str = ""            # 学术背景（如：理工科、文科）
    interests: list = field(default_factory=list)  # 兴趣领域
    preferred_angles: list = field(default_factory=list)  # 偏好的切入角度
    preferred_language_style: str = ""       # 喜欢的语言风格（如：平实严谨、文采飞扬、逻辑清晰）
    
    def to_prompt_context(self) -> str:
        """Convert to prompt context string."""
        if not self.major and not self.academic_background:
            return ""
        
        context = "\n\n【作者背景信息】\n"
        
        if self.major:
            context += f"专业背景：{self.major}\n"
        
        if self.academic_background:
            context += f"学术背景：{self.academic_background}\n"
        
        if self.interests:
            context += f"兴趣领域：{', '.join(self.interests)}\n"
        
        if self.preferred_angles:
            context += f"\n【建议的切入角度偏好】\n"
            context += "\n".join(f"- {angle}" for angle in self.preferred_angles)
        
        if self.preferred_language_style:
            context += f"\n【语言风格偏好】\n{self.preferred_language_style}\n"
        
        return context


@dataclass
class CourseConfig:
    """Configuration for a specific course type."""
    
    # 课程基本信息
    name: str                                    # 课程名称
    domain: str                                  # 学科领域描述
    time_period: Optional[str] = None           # 时间范围（如1840年至今）
    
    # 选题指导
    topic_guidance: str = ""                     # 如何选题目的指导
    angle_examples: list = field(default_factory=list)  # 切入角度示例
    
    # 写作风格
    writing_style: str = "学术严谨，但不失文采"
    citation_format: str = "脚注"
    
    # 特殊要求
    special_requirements: list = field(default_factory=list)
    
    def to_prompt_context(self, user_profile: Optional[UserProfile] = None) -> str:
        """Convert to prompt context string."""
        context = f"""【课程类型】{self.name}
【研究领域】{self.domain}"""
        
        if self.time_period:
            context += f"\n【时间范围】{self.time_period}"
        
        context += f"\n\n【选题指导】\n{self.topic_guidance}"
        
        # 合并课程角度示例和用户偏好角度
        all_angles = list(self.angle_examples)
        if user_profile and user_profile.preferred_angles:
            all_angles.extend(user_profile.preferred_angles)
        
        if all_angles:
            context += f"\n\n【切入角度示例】\n" + "\n".join(f"- {ex}" for ex in all_angles)
        
        context += f"\n\n【写作风格】{self.writing_style}"
        context += f"\n【引用格式】{self.citation_format}"
        
        if self.special_requirements:
            context += f"\n\n【特殊要求】\n" + "\n".join(f"- {req}" for req in self.special_requirements)
        
        # 添加用户背景信息
        if user_profile:
            context += user_profile.to_prompt_context()
            context += f"\n\n【写作偏好说明】\n"
            context += f"请结合作者的{user_profile.academic_background}背景，"
            context += f"在论文中适当体现{', '.join(user_profile.interests)}等视角的分析。"
        
        return context


# 预定义的课程配置
DEFAULT_COURSES = {
    "史纲": CourseConfig(
        name="中国近现代史纲要",
        domain="中国近现代史",
        time_period="1840年至今",
        topic_guidance="论文选题从某个小问题、某段材料、某种观点或某个小角度切入为好，做到以点带面，以小见大，微言大义。论文鼓励原创和独立思考，至少要有一定的自己观点。",
        angle_examples=[
            "某一历史事件的具体细节分析（如某次会议的具体决策过程）",
            "历史人物的思想转变过程（如某位知识分子的观念演变）",
            "某一政策的社会影响考察（如某个改革措施在特定地区的实施效果）",
            "历史文献的解读与分析（如某份档案材料的再解读）",
            "特定历史时期的某个社会现象（如抗战时期的某一文化运动）",
        ],
        writing_style="主题明确，观点鲜明，条理清晰，论证充分，写作规范，语言精炼，文笔流畅，彰显文采",
        citation_format="脚注",
        special_requirements=[
            "必须严格遵循学术规范，切忌剽窃、抄袭和拼凑",
            "摘要300字以内，关键词3-5个用分号隔开",
            "正文分一二三四作为大的区分",
            "正文中的引文注释采取脚注方式",
            "参考文献统一放在文末",
        ],
    ),
    
    "custom": CourseConfig(
        name="自定义课程",
        domain="自定义领域",
        topic_guidance="根据课程特点自主选题，做到以小见大。",
        angle_examples=[],
        writing_style="学术规范，论证充分",
    ),
}


@dataclass
class Config:
    """Application configuration."""
    
    # API settings
    openai_api_key: Optional[str] = None
    openai_base_url: Optional[str] = None
    model: str = "kimi-latest"
    
    # Generation settings
    temperature: float = 0.7
    max_tokens: int = 8000
    
    # Pipeline settings
    max_idea_rounds: int = 5
    max_refinement_rounds: int = 3
    
    # Review mode: "manual" (人工审查) or "auto" (AI自动审查)
    review_mode: str = "manual"
    
    # Paper settings
    min_word_count: int = 2500
    max_word_count: int = 6000
    
    # Output settings
    output_dir: str = "output"
    
    # Course settings
    course_type: str = "史纲"
    course_config: Optional[CourseConfig] = None
    
    # User profile for personalized generation
    user_profile: Optional[UserProfile] = None
    
    # Custom requirements (会覆盖默认配置)
    custom_topic_requirements: Optional[str] = None
    custom_quality_requirements: Optional[str] = None
    
    @classmethod
    def from_env(cls) -> "Config":
        """Load configuration from environment variables."""
        config = cls(
            openai_api_key=os.getenv("OPENAI_API_KEY"),
            openai_base_url=os.getenv("OPENAI_BASE_URL"),
            model=os.getenv("MODEL", "kimi-latest"),
            temperature=float(os.getenv("TEMPERATURE", "0.7")),
            max_tokens=int(os.getenv("MAX_TOKENS", "8000")),
            max_idea_rounds=int(os.getenv("MAX_IDEA_ROUNDS", "5")),
            max_refinement_rounds=int(os.getenv("MAX_REFINEMENT_ROUNDS", "3")),
            review_mode=os.getenv("REVIEW_MODE", "manual").lower(),
            min_word_count=int(os.getenv("MIN_WORD_COUNT", "2500")),
            max_word_count=int(os.getenv("MAX_WORD_COUNT", "6000")),
            output_dir=os.getenv("OUTPUT_DIR", "output"),
            course_type=os.getenv("COURSE_TYPE", "史纲"),
        )
        
        # Load course configuration
        config.course_config = config.get_course_config()
        
        # Load user profile from env or use default
        config.user_profile = config._load_user_profile()
        
        return config
    
    def _load_user_profile(self) -> Optional[UserProfile]:
        """Load user profile from environment or return default."""
        # 检查是否有环境变量设置的用户配置
        if os.getenv("USER_MAJOR") or os.getenv("USER_BACKGROUND"):
            return UserProfile(
                major=os.getenv("USER_MAJOR", ""),
                academic_background=os.getenv("USER_BACKGROUND", ""),
                interests=os.getenv("USER_INTERESTS", "").split(",") if os.getenv("USER_INTERESTS") else [],
                preferred_angles=os.getenv("USER_ANGLES", "").split(",") if os.getenv("USER_ANGLES") else [],
                preferred_language_style=os.getenv("USER_LANGUAGE_STYLE", ""),
            )
        
        # 返回默认用户画像（计算机专业背景）
        return UserProfile(
            major="计算机科学与技术",
            academic_background="理工科",
            interests=["信息技术", "系统工程"],
            preferred_angles=[
                "历史事件中的信息传播机制分析",
                "技术变革对社会结构影响的量化研究",
                "科学思想在中国近现代的传播路径",
            ],
            preferred_language_style="平实严谨，逻辑清晰，适当运用专业术语",
        )
    
    def get_course_config(self) -> CourseConfig:
        """Get configuration for current course type."""
        if self.course_type in DEFAULT_COURSES:
            return DEFAULT_COURSES[self.course_type]
        
        # Try to load from custom config file
        custom_config_path = f"courses/{self.course_type}.json"
        if os.path.exists(custom_config_path):
            with open(custom_config_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                return CourseConfig(**data)
        
        # Return custom template
        return DEFAULT_COURSES["custom"]
    
    def ensure_initialized(self):
        """Ensure all derived fields are initialized."""
        if self.course_config is None:
            self.course_config = self.get_course_config()
        if self.user_profile is None:
            self.user_profile = self._load_user_profile()
        return self
    
    def get_topic_requirements(self, external_file: Optional[str] = None) -> str:
        """Get topic requirements for current course."""
        # Priority: external file > custom requirements > default course config
        
        if external_file and os.path.exists(external_file):
            with open(external_file, 'r', encoding='utf-8') as f:
                return f.read()
        
        if self.custom_topic_requirements:
            return self.custom_topic_requirements
        
        # Generate from course config with user profile
        course = self.course_config or self.get_course_config()
        return f"""1. 选题与{course.domain}相关即可，任选角度。
2. {course.topic_guidance}
3. 论文鼓励原创和独立思考，至少要有一定的自己观点。

{course.to_prompt_context(self.user_profile)}"""
    
    def get_quality_requirements(self, external_file: Optional[str] = None) -> str:
        """Get quality requirements."""
        if external_file and os.path.exists(external_file):
            with open(external_file, 'r', encoding='utf-8') as f:
                return f.read()
        
        if self.custom_quality_requirements:
            return self.custom_quality_requirements
        
        course = self.course_config or self.get_course_config()
        
        return f"""1. 论文必须严格遵循学术规范，要求主题明确，观点鲜明，条理清晰，论证充分，写作规范，语言精炼，文笔流畅。
   - {course.writing_style}
   - 引用格式：{course.citation_format}
   
2. 必须严格遵循学术规范和要求。切忌剽窃、抄袭和拼凑。提倡和鼓励独立思考，彰显文采。

3. 摘要、关键词
   - 摘要：300字以内
   - 关键词：3-5个，用分号隔开
   - 摘要和关键词都用小4号仿宋体

4. 起语段落，一般交代研究背景，引出核心主题、阐述研究意义等，做到语言精练，主题鲜明，言简意赅等。

5. 正文内容（分一二三四作为大的区分）
   - 正文内容：5号宋体，字体行距单倍距离
   - 字数一般不低于2500字，原则上不要超过10000字

6. 正文中的引文注释采取{course.citation_format}方式，字体宋体小5号。
   参考文献统一放在文末，字体宋体小5号。"""
    
    def validate(self) -> bool:
        """Validate configuration."""
        if not self.openai_api_key:
            raise ValueError("OPENAI_API_KEY is required. Set it via environment variable.")
        return True


def list_available_courses() -> Dict[str, str]:
    """List all available course types."""
    return {
        k: v.name for k, v in DEFAULT_COURSES.items() if k != "custom"
    }
