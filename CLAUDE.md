# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 项目概述

这是一个AI驱动的课程项目选题生成和招新文案撰写工具，用于 HCI（人机交互）课程项目。

核心工作流：**输入项目背景/团队信息 → 生成选题 → 分析可行性 → 确定所需角色/技能 → 生成招新文案**

## 常用命令

### 安装依赖
```bash
pip install -r requirements.txt
```

### 运行程序
```bash
# 运行一次性工作流（所有步骤在一个API调用中完成）
python main.py --workflow onepass

# 运行分步工作流（每个步骤单独API调用，默认推荐）
python main.py --workflow stepbystep

# 指定输入输出目录
python main.py --workflow stepbystep --input-dir data --output-dir results

# 自定义输出文件名
python main.py --workflow stepbystep --output-name my_analysis
```

## 项目架构

### 核心组件

1. **[ai_client.py](ai_client.py)** - AI API客户端
   - 使用OpenAI兼容的API（通过环境变量配置）
   - 支持 `chat()`（文本响应）和 `chat_json()`（自动提取JSON）
   - 使用 `extract_json_from_response()` 处理Markdown代码块包装的JSON
   - temperature=0.8，不使用 `response_format=json_object`

2. **[workflow_onepass.py](workflow_onepass.py)** - 一次性生成工作流
   - 单个API调用完成所有步骤
   - 优点：速度快，成本低
   - 缺点：可能在复杂场景下结构稳定性不如分步生成

3. **[workflow_stepbystep.py](workflow_stepbystep.py)** - 分步生成工作流（默认推荐）
   - 4个独立步骤：
     - Step 1: 生成3-5个候选选题
     - Step 2: 分析每个选题的可行性、难度、创新性、风险
     - Step 3: 识别所需角色和技能（判断是否已填补）
     - Step 4: 生成招新文案
   - 优点：更好的结构控制和错误处理能力
   - 缺点：API调用次数多，成本较高

4. **[schema.py](schema.py)** - 输出结构定义
   - 使用 `dataclass` 定义强类型结构
   - `AnalysisResult` 主容器，包含 `ProjectTopic` 列表
   - 提供 `to_json()` 和 `to_markdown()` 方法
   - 结构可直接被前端消费

5. **[utils.py](utils.py)** - 工具函数
   - `read_team_files()` - 读取 `data/` 目录下所有 `.txt` 文件
   - `save_result()` - 同时保存 JSON 和 Markdown 格式到 `results/` 目录
   - `extract_json_from_response()` - 从LLM响应中提取JSON（处理各种格式）

### 数据流程

```
data/*.txt (用户输入)
  ↓
main.py 读取并初始化 AIClient
  ↓
workflow_onepass.py 或 workflow_stepbystep.py
  ↓
AnalysisResult 对象
  ↓
results/{timestamp}_{workflow}.json (结构化输出)
results/{timestamp}_{workflow}.md (可读报告)
```

## 环境变量配置

需要创建 `.env` 文件（参考 [.env.example](.env.example)）：

```
OPENAI_API_KEY=your_api_key_here
OPENAI_BASE_URL=https://api.openai.com/v1  # 或其他兼容API地址
MODEL_NAME=gpt-4o  # 或其他模型
```

## 输入输出格式

### 输入

将团队信息以 `.txt` 格式放入 `data/` 目录，参考 [data/example.txt](data/example.txt)。

### 输出

每个选题包含以下结构化字段：
- `topic_name`: 选题名称
- `description`: 项目描述
- `feasibility`: 可行性分析（score 1-10 + analysis 文本）
- `difficulty`: 难度评分（1-10）
- `innovation`: 创新性评分（1-10）
- `scope`: 项目范围描述
- `risks`: 风险列表
- `required_roles`: 所需角色列表（包含角色名、描述、技能列表、是否已填补）
- `recruitment_copy`: 招新文案

## 开发注意事项

- JSON结构化输出依赖提示词引导，模型可能返回非标准格式（如字典代替列表），代码中包含大量容错处理
- `stepbystep` 工作流包含调试输出（`🔍` 标记），用于查看每步的原始返回
- 修改提示词时需要同时考虑结构稳定性和内容质量
- 扩展新工作流需遵循相同的输入输出接口：`(input_text: str, ai_client: AIClient) -> AnalysisResult`
