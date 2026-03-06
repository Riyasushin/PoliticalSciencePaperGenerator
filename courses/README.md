# 自定义课程配置

此目录用于存放自定义课程配置文件。

## 使用方法

1. 复制 `example_custom.json` 为新的配置文件，如 `国际关系.json`

2. 修改配置内容：
   - `name`: 课程名称
   - `domain`: 研究领域
   - `time_period`: 时间范围（可选）
   - `topic_guidance`: 选题指导
   - `angle_examples`: 切入角度示例列表
   - `writing_style`: 写作风格
   - `citation_format`: 引用格式
   - `special_requirements`: 特殊要求列表（可选）

3. 设置环境变量使用自定义课程：
   ```bash
   export COURSE_TYPE="国际关系"
   python main.py
   ```

## 配置示例

### 国际关系课程

```json
{
  "name": "国际关系概论",
  "domain": "国际关系",
  "topic_guidance": "从具体国际事件或外交案例切入，运用国际关系理论进行分析",
  "angle_examples": [
    "某次外交谈判的策略分析",
    "国际组织的决策过程研究",
    "大国关系的具体互动案例"
  ],
  "writing_style": "理论分析与现实案例相结合，逻辑严密",
  "citation_format": "脚注"
}
```

### 社会学课程

```json
{
  "name": "社会学概论",
  "domain": "社会学",
  "topic_guidance": "关注社会现象，运用社会学理论进行分析",
  "angle_examples": [
    "某一社会群体的行为模式",
    "具体社会问题的成因分析",
    "社会变迁中的个体经历"
  ],
  "writing_style": "理论与实证相结合，关注社会现实",
  "citation_format": "脚注"
}
```
