# HLC Test Phase 1 - AI Project Topic Generator & Recruiter

验证核心AI工作流：输入项目背景/团队信息 → 生成选题 → 分析可行性 → 确定所需角色/技能 → 生成招新文案

## 功能说明

1. 用户将团队信息 `.txt` 文件放入 `/data` 文件夹
2. 运行程序
3. 程序输出：
   - Markdown格式分析结果（选题、可行性、招新文案等）保存到 `/results` 文件夹
   - 结构化JSON输出也保存到 `/results` 文件夹

## 项目结构

```
hcl_test_phase1/
├── data/               # 用户放入团队信息txt文件
├── results/            # 输出结果保存位置
├── .env.example        # 环境变量示例
├── requirements.txt    # Python依赖
├── main.py             # 主程序入口
├── ai_client.py        # AI API客户端
├── workflow_onepass.py # 一次性生成工作流
├── workflow_stepbystep.py # 分步生成工作流
├── schema.py           # 输出结构定义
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

## 运行

```bash
# 运行一次性工作流
python main.py --workflow onepass

# 运行分步工作流
python main.py --workflow stepbystep
```

## 输出格式

JSON输出包含固定字段：
- `topic_name`: 选题名称
- `description`: 项目描述
- `feasibility`: 可行性分析（1-10分 + 文字说明）
- `difficulty`: 难度（1-10分）
- `risks`: 风险列表
- `required_roles`: 所需角色列表，每个角色包含名称、所需技能、描述
- `recruitment_copy`: 招新文案
