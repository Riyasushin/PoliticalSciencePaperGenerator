# 政治课论文自动生成器

基于 Refine 的智能论文生成系统，支持多种政治课程类型，并能根据你的专业背景生成契合的论文。

## 快速开始

### 1. 安装

```bash
cd political_paper_agent

# 使用 uv (推荐)
uv sync

# 或使用 pip
pip install -r requirements.txt
```

### 2. 配置 API

```bash
# 获取 Kimi API Key: https://platform.moonshot.cn/
export OPENAI_API_KEY="sk-your-kimi-api-key"
export OPENAI_BASE_URL="https://api.moonshot.cn/v1"
```

### 3. 运行生成（交互式流程）

```bash
# 运行后会进入交互式选题流程
python main.py --author "你的名字" --student-id "你的学号"
```

**交互式选题流程：**

```
Step 1: AI生成3个选题想法
        ↓
Step 2: AI评审筛选（淘汰不合格的）
        ↓
Step 3: 你查看通过的选题并拍板：
        • 选择某个通过的选题
        • 都不满意 → 打回重新生成（可多次）
        • 输入你自己的选题想法
        ↓
Step 4: 进入文章撰写阶段...
```

生成的 Word 文档会保存在 `output/` 目录。

---

## 支持的课程类型

| 代码 | 课程名称 | 适合切入角度 |
|------|----------|--------------|
| `史纲` | 中国近现代史纲要 | 历史事件分析、文献解读 |
| `马原` | 马克思主义基本原理 | 理论分析、现实应用 |
| `毛概` | 毛泽东思想和中国特色社会主义理论体系概论 | 政策分析、实践案例 |
| `思修` | 思想道德与法治 | 社会现象、伦理分析 |
| `形策` | 形势与政策 | 时事热点、政策解读 |
| `custom` | 自定义课程 | 按需配置 |

### 切换课程类型

```bash
# 马原论文
python main.py --course 马原 --author "张三"

# 形策论文（时事热点）
python main.py --course 形策 --author "张三" --max-words 4000

# 思修论文
python main.py --course 思修 --author "李四"
```

---

## 个性化背景配置

系统已默认配置**计算机专业、理工科背景**，会生成技术视角相关的选题。

### 默认配置

- **专业**：计算机科学与技术
- **学术背景**：理工科
- **兴趣领域**：信息技术、数学建模、数据分析、系统工程
- **偏好切入角度**：
  - 历史事件中的**信息传播机制**分析
  - **技术变革**对社会结构影响的量化研究
  - 历史数据的**可视化与模式识别**
  - **科学思想**在中国近现代的传播路径
  - **工程管理**思想在革命建设中的应用
  - **密码学/通信技术**在某历史时期的作用
- **语言风格**：平实严谨，逻辑清晰，适当运用专业术语

### 自定义背景

#### 方法1: 环境变量（临时）

```bash
export USER_MAJOR="人工智能"
export USER_BACKGROUND="理工科"
export USER_INTERESTS="深度学习,算法设计,复杂网络"
export USER_LANGUAGE_STYLE="逻辑严密，善用数据论证，语言简洁有力"
python main.py --course 史纲
```

#### 方法2: .env 文件（推荐）

创建 `.env` 文件：

```bash
# API 配置
OPENAI_API_KEY=sk-your-kimi-api-key
OPENAI_BASE_URL=https://api.moonshot.cn/v1

# 课程类型
COURSE_TYPE=史纲

# 你的背景配置
USER_MAJOR=软件工程
USER_BACKGROUND=理工科
USER_INTERESTS=系统架构,网络安全,数据科学
USER_LANGUAGE_STYLE=平实严谨，逻辑清晰，善用案例分析
```

然后直接运行：

```bash
python main.py --author "张三"
```

---

## 完整命令参数

```
python main.py [选项]

选项:
  --course TEXT           课程类型 (默认: 史纲)
  --list-courses          列出支持的课程类型
  --author TEXT           作者姓名
  --student-id TEXT       学号
  --topic-file PATH       自定义选题要求文件 (覆盖默认)
  --quality-file PATH     自定义质量要求文件 (覆盖默认)
  --output-dir TEXT       输出目录 (默认: output)
  --max-words INTEGER     最大字数限制 (默认: 6000)
  --no-intermediates      不保存中间结果
  --auto-review           使用AI自动审查模式（不交互，自动选择最佳选题）
  -h, --help              显示帮助信息
```

### 使用示例

```bash
# 基础用法
python main.py --author "张三" --student-id "2024001"

# 指定课程和字数
python main.py --course 马原 --author "张三" --max-words 5000

# 使用自定义要求文件
python main.py --course 史纲 --topic-file ./老师的要求.md --quality-file ./格式要求.md

# AI自动审查模式（无需交互，适合批量生成）
python main.py --course 史纲 --auto-review

# 查看支持的课程
python main.py --list-courses
```

---

## 审查模式说明

系统支持两种选题审查模式：

### 1. 人工审查模式（默认）

```bash
# 环境变量设置
export REVIEW_MODE=manual

# 或直接运行（默认）
python main.py
```

**特点：**
- AI生成选题后，用户可查看并选择
- **支持多次打回**：最多可打回 `MAX_IDEA_ROUNDS-1` 次重新生成
- 用户可输入自己的选题想法
- 每轮显示剩余打回次数

**交互流程：**
```
首次生成选题 | 最多可打回 4 次
    ↓
[显示通过的选题]
    ↓
选择: 1-3. 选择选题 | 4. 都不满意，打回重新生成 | 5. 输入自己的选题
```

### 2. AI自动审查模式

```bash
# 环境变量设置
export REVIEW_MODE=auto

# 或命令行参数
python main.py --auto-review
```

**特点：**
- **全自动**：无需用户交互
- AI自动选择评分最高的通过选题
- 适合批量生成或快速测试
- 达到最大轮次仍未通过时，自动选择最佳选题

---

## 三层架构说明

```
┌─────────────────────────────────────────────────────────────┐
│                    Political Paper Agent                     │
├─────────────────────────────────────────────────────────────┤
│  Part 1: 选题探索层                                          │
│  ┌─────────────┐    ┌─────────────┐    ┌─────────────┐      │
│  │ SubAgentA   │───→│ SubAgentB   │───→│  Selector   │      │
│  │ (Generator) │    │  (Reviewer) │    │(人工/AI)    │      │
│  └─────────────┘    └─────────────┘    └─────────────┘      │
│                                                              │
│  • AI生成多个选题想法，结合用户背景                          │
│  • AI评审筛选：淘汰不合格的，保留优质的（评分>80）            │
│  • 人工模式：用户从通过选题中拍板，可多次打回                │
│  • 自动模式：AI自动选择评分最高的通过选题                    │
├─────────────────────────────────────────────────────────────┤
│  Part 2: 文章撰写层                                          │
│  ┌─────────────┐         ┌─────────────┐                    │
│  │ WriterAgent │ ──────→ │ Refinement  │ 多轮Refine优化     │
│  │  (初稿撰写)  │         │   Agent     │                    │
│  └─────────────┘         └─────────────┘                    │
│                                                              │
│  • 撰写完整论文（摘要、正文四章、结论、参考文献）           │
│  • 多轮修改：内容深化、结构优化、语言润色、论证加强         │
├─────────────────────────────────────────────────────────────┤
│  Part 3: 格式输出层                                          │
│  ┌─────────────────────────────────────┐                    │
│  │        DocxGenerator                │                    │
│  │  按格式要求生成Word文档              │                    │
│  └─────────────────────────────────────┘                    │
│                                                              │
│  • 4号宋体标题、小4仿宋摘要、5号宋体正文                    │
│  • 自动处理脚注、参考文献、行距等格式                       │
└─────────────────────────────────────────────────────────────┘
```

### 你是拍板人（人工模式）！

与其他自动写作工具不同，本系统让你参与关键决策：

**流程：AI生成 → AI评审筛选 → 你拍板决定**

1. **AI先筛选** - SubAgentB 评审所有选题，淘汰不合格的（评分<80），只保留优质的给你看
2. **你来做决定** - 从AI通过的选题中选择，或者：
   - 都不满意 → 打回让AI重新生成（可多次）
   - 有想法 → 输入你自己的选题

**多次打回机制：**
- 默认最多 5 轮生成，可打回 4 次
- 每次打回的反馈会传递给AI，指导下一次生成
- 达到上限后自动选择最佳选题

这样你不需要看低质量的选题，只做最终决策！

---

## 输出文件

运行后会生成以下文件：

```
output/
├── 政治课论文_[课程]_[标题]_[时间戳].docx   # 最终论文（Word格式）
├── 01_idea_[时间戳].json                      # 选题中间结果
└── 02_draft_[时间戳].json                     # 初稿中间结果
```

### 格式规范

生成的 Word 文档自动遵循学术格式：

| 元素 | 格式 |
|------|------|
| 正标题 | 4号宋体字，居中 |
| 副标题 | 5号宋体字，居中 |
| 摘要 | 300字以内，小4号仿宋体 |
| 关键词 | 3-5个，分号隔开，小4号仿宋体 |
| 正文 | 5号宋体，单倍行距，首行缩进 |
| 脚注 | 宋体小5号 |
| 参考文献 | 宋体小5号，文末 |

---

## 自定义课程配置

如果预设课程不满足需求，可以创建自定义配置。

### 方法1: 使用 custom 类型 + 要求文件

```bash
# 创建要求文件
cat > my_topic.md << 'EOF'
1. 选题与国际关系相关
2. 从具体外交事件或国际协议切入
3. 鼓励运用数据分析方法
EOF

# 使用自定义要求
python main.py --course custom --topic-file ./my_topic.md
```

### 方法2: 创建课程配置文件

创建 `courses/国际关系.json`：

```json
{
  "name": "国际关系概论",
  "domain": "国际关系",
  "topic_guidance": "从具体国际事件或外交案例切入，运用国际关系理论进行分析",
  "angle_examples": [
    "某次外交谈判的策略分析",
    "国际组织的决策过程研究"
  ],
  "writing_style": "理论分析与现实案例相结合，逻辑严密",
  "citation_format": "脚注"
}
```

使用：

```bash
export COURSE_TYPE="国际关系"
python main.py
```

---

## 环境变量参考

| 变量 | 说明 | 默认值 |
|------|------|--------|
| `OPENAI_API_KEY` | API密钥（必需） | - |
| `OPENAI_BASE_URL` | API基础URL | `https://api.moonshot.cn/v1` |
| `MODEL` | 模型名称 | `kimi-latest` |
| `COURSE_TYPE` | 默认课程类型 | `史纲` |
| `REVIEW_MODE` | 审查模式：`manual`(人工) 或 `auto`(AI自动) | `manual` |
| `MAX_IDEA_ROUNDS` | 最大选题生成轮次 | `5` |
| `MAX_REFINEMENT_ROUNDS` | 最大论文优化轮次 | `3` |
| `USER_MAJOR` | 你的专业 | `计算机科学与技术` |
| `USER_BACKGROUND` | 学术背景 | `理工科` |
| `USER_INTERESTS` | 兴趣领域（逗号分隔） | `信息技术,数学建模,数据分析,系统工程` |
| `USER_LANGUAGE_STYLE` | 语言风格偏好 | `平实严谨，逻辑清晰，适当运用专业术语` |
| `MIN_WORD_COUNT` | 最小字数 | `2500` |
| `MAX_WORD_COUNT` | 默认最大字数 | `6000` |
| `OUTPUT_DIR` | 输出目录 | `output` |

---

## 典型使用场景

### 场景1: 计算机专业学生写史纲论文

```bash
# 已默认配置计算机背景，直接运行
python main.py --author "张三" --student-id "2024001234"

# 可能生成的选题：
# - "抗战时期密码技术的发展与情报战研究——以军统密电码为例"
# - "近代中国科学共同体的信息传播网络分析（1912-1949）"
```

### 场景2: 马原课程结合技术伦理

```bash
export USER_INTERESTS="人工智能伦理,算法公平性,技术哲学"
python main.py --course 马原 --author "张三"

# 可能生成的选题：
# - "从马克思主义技术观看人工智能发展的社会矛盾"
```

### 场景3: 老师给了具体要求

```bash
# 保存老师的要求到文件
python main.py --course 史纲 \
    --topic-file ./老师给的选题要求.md \
    --quality-file ./老师给的格式要求.md \
    --author "张三"
```

### 场景4: 批量快速生成（自动模式）

```bash
# 使用AI自动审查，无需交互
export REVIEW_MODE=auto
python main.py --course 史纲 --author "张三"

# 或一次性生成多篇
for i in {1..5}; do
    python main.py --course 史纲 --auto-review --author "张三"
done
```

### 场景5: 多次打回直到满意

```bash
# 增加最大生成轮次
export MAX_IDEA_ROUNDS=10  # 可打回9次
python main.py --course 史纲 --author "张三"

# 交互时会显示：
# 首次生成选题 | 最多可打回 9 次
# 第 3 轮生成 | 还可打回 7 次
# ...
```

---

## License

MIT
