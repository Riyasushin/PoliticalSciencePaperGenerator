#!/bin/bash
# 示例运行脚本

# 检查环境变量
if [ -z "$OPENAI_API_KEY" ]; then
    echo "错误: 请设置 OPENAI_API_KEY 环境变量"
    echo ""
    echo "Kimi API (推荐):"
    echo "  export OPENAI_API_KEY='sk-your-kimi-key'"
    echo "  export OPENAI_BASE_URL='https://api.moonshot.cn/v1'"
    echo ""
    echo "OpenAI API:"
    echo "  export OPENAI_API_KEY='sk-your-openai-key'"
    echo "  export OPENAI_BASE_URL='https://api.openai.com/v1'"
    exit 1
fi

# 创建输出目录
mkdir -p output

echo "======================================"
echo "政治课论文自动生成器 - 示例运行"
echo "======================================"
echo ""

# 显示支持的课程
python main.py --list-courses
echo ""

# 检查是否指定了课程类型
COURSE=${COURSE_TYPE:-"史纲"}
echo "当前课程类型: $COURSE"
echo ""

# 运行生成器
python main.py \
    --course "$COURSE" \
    --author "示例作者" \
    --student-id "20240000" \
    --output-dir "output" \
    --max-words 5000

echo ""
echo "======================================"
echo "运行完成！"
echo "======================================"
