"""
One-pass workflow: 一次性生成所有结果
在一个API调用中完成所有步骤
"""

from schema import AnalysisResult, ProjectTopic, Feasibility, RequiredRole, RequiredSkill
from ai_client import AIClient
import json


SYSTEM_PROMPT = """你是一个专业的课程项目选题顾问和团队招聘文案撰写助手。
用户会提供课程背景、方向偏好和现有团队信息，请你：

1. 根据背景生成3-5个合适的候选项目选题
2. 对每个选题分析可行性、难度、创新性、项目范围和潜在风险
3. 根据选题内容确定需要哪些角色和技能
4. 根据项目方向和团队缺口撰写招新文案

请按照要求的JSON格式输出结果。
只输出JSON，不要有其他解释性文字。如果你的JSON被三个反引号包裹也是可以接受的。"""

USER_PROMPT_TEMPLATE = """以下是用户提供的项目背景和团队信息：

{input_text}

请生成项目选题分析结果。输出严格遵循以下JSON格式：

{{
  "project_background": "提取整理后的项目背景和方向偏好",
  "team_info": [
    {{
      "name": "成员姓名",
      "role": "当前角色/方向",
      "skills": ["技能1", "技能2"]
    }}
  ],
  "topics": [
    {{
      "topic_name": "选题名称",
      "description": "项目详细描述",
      "feasibility": {{
        "score": 1-10的分数,
        "analysis": "可行性分析文字说明"
      }},
      "difficulty": 1-10的分数,
      "innovation": 1-10的分数,
      "scope": "项目范围描述",
      "risks": ["风险1", "风险2"],
      "required_roles": [
        {{
          "role_name": "角色名称",
          "description": "角色职责描述",
          "required_skills": [
            {{
              "skill_name": "技能名称",
              "description": "技能简要说明"
            }}
          ],
          "is_filled": false
        }}
      ],
      "recruitment_copy": "针对团队缺口撰写的招新文案，语气热情吸引人"
    }}
  ]
}}

注意：
- is_filled根据现有团队判断该角色是否已经有人填补
- 分数范围严格控制在1-10
- 生成3-5个不同方向的选题
- 保持JSON格式正确，不要有 trailing commas"""


def run_onepass(input_text: str, ai_client: AIClient) -> AnalysisResult:
    """运行一次性工作流"""
    prompt = USER_PROMPT_TEMPLATE.format(input_text=input_text)
    result_json = ai_client.chat_json(prompt, SYSTEM_PROMPT)

    # 转换为强类型对象
    topics = []
    for t in result_json.get("topics", []):
        feasibility = Feasibility(
            score=t["feasibility"]["score"],
            analysis=t["feasibility"]["analysis"]
        )
        required_roles = []
        for r in t.get("required_roles", []):
            skills = [
                RequiredSkill(
                    skill_name=s["skill_name"],
                    description=s.get("description", "")
                ) for s in r.get("required_skills", [])
            ]
            required_roles.append(RequiredRole(
                role_name=r["role_name"],
                description=r["description"],
                required_skills=skills,
                is_filled=r.get("is_filled", False)
            ))
        topic = ProjectTopic(
            topic_name=t["topic_name"],
            description=t["description"],
            feasibility=feasibility,
            difficulty=t["difficulty"],
            innovation=t["innovation"],
            scope=t["scope"],
            risks=t.get("risks", []),
            required_roles=required_roles,
            recruitment_copy=t["recruitment_copy"]
        )
        topics.append(topic)

    analysis_result = AnalysisResult(
        original_input=input_text,
        project_background=result_json["project_background"],
        team_info=result_json.get("team_info", []),
        topics=topics,
        workflow_type="onepass"
    )

    return analysis_result
