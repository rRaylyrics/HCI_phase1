# HCI Test Phase 1 - AI Project Topic Generator & Recruiter

验证核心AI工作流：输入项目背景/团队信息 → 生成选题 → 分析可行性 → 确定所需角色/技能 → 生成招新文案

## 功能说明

本项目提供两种使用方式：

### 方式一：命令行工具
1. 用户将团队信息 `.txt` 文件放入 `/data` 文件夹
2. 运行程序
3. 程序输出：
   - Markdown格式分析结果（选题、可行性、招新文案等）保存到 `/results` 文件夹
   - 结构化JSON输出也保存到 `/results` 文件夹

### 方式二：FastAPI 服务
1. 启动API服务
2. 通过HTTP POST请求发送课程背景、团队现状、兴趣方向等信息
3. 返回符合前端需求的JSON格式数据

## 项目结构

```
HCI_phase1/
├── data/               # 用户放入团队信息txt文件
├── results/            # 命令行工具输出结果保存位置
├── app/                # API服务模块
│   ├── schemas.py       # Pydantic请求/响应模型
│   ├── services/        # 服务层
│   │   ├── ai_service.py       # AI生成服务
│   │   └── mock_service.py     # Mock数据服务
│   └── data/           # Mock数据
│       └── mock_response.json
├── .env.example        # 环境变量示例
├── requirements.txt    # Python依赖
├── main.py             # 命令行工具入口
├── main_api.py         # FastAPI服务入口
├── ai_client.py        # AI API客户端
├── workflow_onepass.py # 一次性生成工作流
├── workflow_stepbystep.py # 分步生成工作流
├── schema.py           # 命令行工具输出结构定义
├── utils.py            # 工具函数
└── REPORT.md           # 探索报告
```

## 环境变量配置

需要配置以下环境变量（可以放在 `.env` 文件中）：

```
OPENAI_API_KEY=your_api_key_here
OPENAI_BASE_URL=https://api.openai.com/v1  # 或你的API地址
MODEL_NAME=gpt-4o  # 或你的模型名称
```

## 安装依赖

```bash
pip install -r requirements.txt
```

## 使用方式

### 1. 命令行工具

```bash
# 运行一次性工作流
python main.py --workflow onepass

# 运行分步工作流（推荐）
python main.py --workflow stepbystep

# 指定输入输出目录
python main.py --workflow stepbystep --input-dir data --output-dir results
```

### 2. FastAPI 服务

启动服务：
```bash
python main_api.py
```

服务将在 `http://localhost:8000` 启动，提供以下端点：

- `GET /` - API信息
- `GET /health` - 健康检查
- `POST /generate` - 生成项目选题和招新文案

#### API 使用示例

使用curl测试：
```bash
curl -X POST "http://localhost:8000/generate" \
  -H "Content-Type: application/json" \
  -d '{
    "course_context": "HCI课程项目",
    "team_status": "现有2人，前端和产品",
    "interest_direction": "AI辅助协作工具",
    "constraints": "时间限制为4周",
    "extra_notes": "希望有明确的用户场景"
  }'
```

请求参数（GenerateRequest）：
- `course_context`: 课程背景描述（必填）
- `team_status`: 团队现状描述（必填）
- `interest_direction`: 兴趣方向（必填）
- `constraints`: 约束条件（可选）
- `extra_notes`: 额外备注（可选）

响应格式（GenerateResponse）：
```json
{
  "topics": [
    {
      "id": "topic_1",
      "title": "选题名称",
      "summary": "项目摘要",
      "fit_reason": "适配原因说明",
      "analysis": {
        "background": "背景分析",
        "advantages": ["优势1", "优势2"],
        "risks": ["风险1", "风险2"],
        "suggestions": ["建议1", "建议2"]
      },
      "required_roles": [
        {
          "role": "角色名称",
          "skills": ["技能1", "技能2"]
        }
      ],
      "missing_roles": ["角色1", "角色2"],
      "recruitment_post": "招新文案内容"
    }
  ]
}
```

## 输出格式

### 命令行工具输出
JSON输出包含固定字段：
- `topic_name`: 选题名称
- `description`: 项目描述
- `feasibility`: 可行性分析（1-10分 + 文字说明）
- `difficulty`: 难度（1-10分）
- `innovation`: 创新性（1-10分）
- `scope`: 项目范围描述
- `risks`: 风险列表
- `required_roles`: 所需角色列表，每个角色包含名称、所需技能、描述、是否已填补
- `recruitment_copy`: 招新文案

### API服务输出
返回符合 `app/schemas.py` 定义的 `GenerateResponse` 格式，见上文API使用示例。
