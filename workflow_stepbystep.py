"""
Step-by-step workflow: 分步生成结果
1. 生成选题
2. 分析每个选题可行性
3. 识别所需角色技能
4. 生成招新文案
每步一个API调用
"""

from schema import AnalysisResult, ProjectTopic, Feasibility, RequiredRole, RequiredSkill
from ai_client import AIClient
import json

STEP1_SYSTEM = """你是一个专业的课程项目选题顾问。
根据用户提供的课程背景、方向偏好和团队信息，生成3-5个合适的候选项目选题。"""

STEP1_PROMPT = """以下是项目背景和团队信息：

{input_text}

请生成3-5个候选项目选题，输出JSON格式如下：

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
      "description": "项目简要描述",
      "direction_preference": "项目方向分类"
    }}
  ]
}}

只输出JSON，不要其他内容。"""


STEP2_SYSTEM = """你是一个专业的项目分析师，请对这个项目选题进行深入分析。
分析包括：可行性评分(1-10)、难度评分(1-10)、创新性评分(1-10)、项目范围描述、列出潜在风险。"""

STEP2_PROMPT = """项目选题: {topic_name}

项目描述: {description}

现有团队信息:
{team_info}

请输出分析结果，JSON格式如下：

{{
  "feasibility": {{
    "score": 1-10分数,
    "analysis": "可行性分析文字说明"
  }},
  "difficulty": {{
    "score": 1-10分数,
    "analysis": "难度分析文字说明"
  }},
  "innovation": {{
    "score": 1-10分数,
    "analysis": "创新性分析文字说明"
  }},
  "scope": "项目范围详细描述",
  "risks": ["风险1", "风险2"]
}}

只输出JSON，不要其他内容。"""


STEP3_SYSTEM = """你是一个团队架构分析师，请根据这个项目的内容，分析需要哪些角色和技能。
判断哪些角色已经被现有团队填补，哪些还空缺。"""

STEP3_PROMPT = """项目选题: {topic_name}

项目描述: {description}

现有团队成员:
{team_info}

请输出所需角色列表，JSON格式如下：

{{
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
  ]
}}

注意：is_filled根据现有团队判断该角色是否已经有人填补。只输出JSON，不要其他内容。"""


STEP4_SYSTEM = """你是一个招人文案撰写专家，请根据项目方向和团队缺口，撰写一份吸引人的招新文案。
语气要热情真诚，突出项目的吸引人之处和期待什么样的同学加入。"""

STEP4_PROMPT = """项目选题: {topic_name}

项目描述: {description}

空缺角色需要:
{vacancies}

请撰写一段招新文案，适合在班级群/朋友圈发布。输出JSON格式如下：

{{
  "recruitment_copy": "招新文案内容"
}}

只输出JSON，不要其他内容。"""


def run_stepbystep(input_text: str, ai_client: AIClient) -> AnalysisResult:
    """运行分步工作流"""

    # Step 1: 生成候选选题
    print("步骤 1/4: 生成候选选题...")
    step1_prompt = STEP1_PROMPT.format(input_text=input_text)
    step1_result = ai_client.chat_json(step1_prompt, STEP1_SYSTEM)

    # 容错处理
    print(f"🔍 Step1 返回: {json.dumps(step1_result, indent=2, ensure_ascii=False)}")
    
    if "topics" not in step1_result:
        print(f"❌ 模型返回缺少 topics 字段")
        exit(1)
    
    raw_topics = step1_result.get("topics", [])
    if isinstance(raw_topics, dict):
        # 如果误生成了字典而不是列表，尝试转成列表
        if "topic" in raw_topics:
            raw_topics = [raw_topics["topic"]]
        elif "items" in raw_topics:
            raw_topics = raw_topics["items"]
    
    if not isinstance(raw_topics, list):
        print(f"❌ topics 不是列表，原始返回: {json.dumps(raw_topics, indent=2, ensure_ascii=False)}")
        exit(1)
    
    project_background = step1_result.get("project_background", input_text)
    team_info = step1_result.get("team_info", [])
    
    final_topics = []

    # Step 2-4: 对每个选题分步处理
    for i, topic in enumerate(raw_topics, 1):
        print(f"步骤 2-4/{len(raw_topics)}: 处理选题 {i}: {topic.get('topic_name', 'unknown')}")

        # Step 2: 分析可行性、难度等
        step2_prompt = STEP2_PROMPT.format(
            topic_name=topic["topic_name"],
            description=topic["description"],
            team_info=json.dumps(team_info, ensure_ascii=False, indent=2)
        )
        step2_result = ai_client.chat_json(step2_prompt, STEP2_SYSTEM)

        # 完整容错处理各种错误结构
        print(f"🔍 Step2 返回: {json.dumps(step2_result, indent=2, ensure_ascii=False)}")
        
        if "feasibility" not in step2_result:
            print(f"❌ 模型返回缺少 feasibility 字段")
            exit(1)
        
        feasibility_data = step2_result["feasibility"]
        # 如果 feasibility 是列表，取第一个元素
        if isinstance(feasibility_data, list) and len(feasibility_data) > 0:
            feasibility_data = feasibility_data[0]
        
        # 如果还是不是字典，报错退出并打印
        if not isinstance(feasibility_data, dict):
            print(f"❌ feasibility 结构不正确，应该是字典，但得到: {type(feasibility_data)}")
            print(f"原始内容: {json.dumps(feasibility_data, indent=2, ensure_ascii=False)}")
            exit(1)
            
        if "score" not in feasibility_data:
            print(f"❌ feasibility 缺少 score 字段")
            exit(1)

        feasibility = Feasibility(
            score=feasibility_data["score"],
            analysis=feasibility_data.get("analysis", "")
        )
        
        # 处理 difficulty
        difficulty_data = step2_result.get("difficulty", {
            "score": 5,
            "analysis": "中等难度"
        })
        # 处理可能的字段名错误
        if isinstance(difficulty_data, dict) and "Knowledge" in difficulty_data:
            difficulty_data = {
                "score": difficulty_data.get("score", difficulty_data.get("Knowledge", 5)),
                "analysis": difficulty_data.get("analysis", "")
            }
        if isinstance(difficulty_data, int):
            difficulty_data = {
                "score": difficulty_data,
                "analysis": ""
            }
        if isinstance(difficulty_data, list) and len(difficulty_data) > 0:
            difficulty_data = difficulty_data[0]
        
        # 处理 innovation
        innovation_data = step2_result.get("innovation", {
            "score": 5,
            "analysis": "中等创新"
        })
        # 处理可能的字段名错误（如 "Knowledge"）
        if isinstance(innovation_data, dict) and "Knowledge" in innovation_data:
            innovation_data = {
                "score": innovation_data.get("score", innovation_data.get("Knowledge", 5)),
                "analysis": innovation_data.get("analysis", "")
            }
        if isinstance(innovation_data, int):
            innovation_data = {
                "score": innovation_data,
                "analysis": ""
            }
        if isinstance(innovation_data, list) and len(innovation_data) > 0:
            innovation_data = innovation_data[0]
        
        scope = step2_result.get("scope", "规模适合课程项目")
        if isinstance(scope, list):
            scope = " ".join(str(x) for x in scope)
        
        risks = step2_result.get("risks", [])
        if not isinstance(risks, list):
            risks = [str(risks)]

        # Step 3: 识别所需角色技能
        step3_prompt = STEP3_PROMPT.format(
            topic_name=topic["topic_name"],
            description=topic["description"],
            team_info=json.dumps(team_info, ensure_ascii=False, indent=2)
        )
        step3_result = ai_client.chat_json(step3_prompt, STEP3_SYSTEM)

        print(f"🔍 Step3 返回: {json.dumps(step3_result, indent=2, ensure_ascii=False)}")
        
        required_roles = []
        raw_roles = step3_result.get("required_roles", [])
        if isinstance(raw_roles, dict):
            raw_roles = [raw_roles]
        
        if not isinstance(raw_roles, list):
            raw_roles = []
        
        for r in raw_roles:
            if not isinstance(r, dict):
                continue
            
            skills = []
            raw_skills = r.get("required_skills", [])
            if isinstance(raw_skills, list):
                for s in raw_skills:
                    if isinstance(s, dict):
                        skills.append(RequiredSkill(
                            skill_name=s.get("skill_name", ""),
                            description=s.get("description", "")
                        ))
                    elif isinstance(s, str):
                        skills.append(RequiredSkill(
                            skill_name=s,
                            description=""
                        ))
            
            required_roles.append(RequiredRole(
                role_name=r.get("role_name", "未知角色"),
                description=r.get("description", ""),
                required_skills=skills,
                is_filled=r.get("is_filled", False)
            ))

        # Step 4: 生成招新文案
        vacancies = [f"- {r.role_name}: {r.description}" for r in required_roles if not r.is_filled]
        if not vacancies:
            vacancies_text = "我们团队已经完整，但欢迎对这个方向感兴趣的同学加入交流"
        else:
            vacancies_text = "\n".join(vacancies)

        step4_prompt = STEP4_PROMPT.format(
            topic_name=topic["topic_name"],
            description=topic["description"],
            vacancies=vacancies_text
        )
        step4_result = ai_client.chat_json(step4_prompt, STEP4_SYSTEM)
        
        print(f"🔍 Step4 返回: {json.dumps(step4_result, indent=2, ensure_ascii=False)}")
        
        recruitment_copy = step4_result.get("recruitment_copy", "")
        if not recruitment_copy and "text" in step4_result:
            recruitment_copy = step4_result["text"]

        # 组装最终选题
        final_topic = ProjectTopic(
            topic_name=topic["topic_name"],
            description=topic["description"],
            feasibility=feasibility,
            difficulty=difficulty_data,
            innovation=innovation_data,
            scope=scope,
            risks=risks,
            required_roles=required_roles,
            recruitment_copy=recruitment_copy
        )
        final_topics.append(final_topic)

    # 组装最终结果
    analysis_result = AnalysisResult(
        original_input=input_text,
        project_background=project_background,
        team_info=team_info,
        topics=final_topics,
        workflow_type="stepbystep"
    )

    return analysis_result
