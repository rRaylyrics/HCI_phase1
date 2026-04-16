import sys
from pathlib import Path

# 添加项目根目录到Python路径，以便导入 ai_client 和 workflow_stepbystep
project_root = Path(__file__).resolve().parent.parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from ai_client import AIClient
from workflow_stepbystep import run_stepbystep
from app.schemas import GenerateRequest, GenerateResponse, RoleSkill, TopicItem, TopicAnalysis


def generate_topic_package(data: GenerateRequest) -> GenerateResponse:
    """
    调用AI生成项目选题，返回符合 GenerateResponse 格式的数据
    """
    # 构建 AI 工作流所需的输入文本
    input_parts = [
        f"课程背景: {data.course_context}",
        f"团队现状: {data.team_status}",
        f"兴趣方向: {data.interest_direction}",
    ]
    if data.constraints:
        input_parts.append(f"约束条件: {data.constraints}")
    if data.extra_notes:
        input_parts.append(f"额外备注: {data.extra_notes}")

    input_text = "\n".join(input_parts)

    # 初始化 AI 客户端并运行工作流
    try:
        ai_client = AIClient()
        result = run_stepbystep(input_text, ai_client)
    except Exception as e:
        # 如果 AI 调用失败，返回错误信息
        print(f"AI 调用失败: {e}")
        raise

    # 将 AnalysisResult 转换为 GenerateResponse
    topics = []
    for idx, topic in enumerate(result.topics, 1):
        # 转换 required_roles 为 RoleSkill 格式
        required_roles = [
            RoleSkill(
                role=role.role_name,
                skills=[s.skill_name for s in role.required_skills]
            )
            for role in topic.required_roles
        ]

        # 计算 missing_roles (未填补的角色)
        missing_roles = [
            role.role_name for role in topic.required_roles if not role.is_filled
        ]

        # 生成 fit_reason
        fit_reason = (
            f"可行性评分: {topic.feasibility.score}/10。"
            f"{topic.feasibility.analysis}"
        )

        # 转换 difficulty 和 innovation 为分析内容
        difficulty_score = topic.difficulty.get("score", 5) if isinstance(topic.difficulty, dict) else 5
        innovation_score = topic.innovation.get("score", 5) if isinstance(topic.innovation, dict) else 5

        # 构建优势列表
        advantages = []
        if difficulty_score <= 6:
            advantages.append("难度适中，适合课程项目周期完成")
        if innovation_score >= 7:
            advantages.append("创新性较强，有明确亮点")
        if result.team_info:
            advantages.append("团队现有技能基础较好")

        # 组合背景说明
        background_parts = [topic.scope]
        if isinstance(topic.difficulty, dict) and topic.difficulty.get("analysis"):
            background_parts.append(f"难度分析: {topic.difficulty['analysis']}")
        if isinstance(topic.innovation, dict) and topic.innovation.get("analysis"):
            background_parts.append(f"创新性分析: {topic.innovation['analysis']}")
        background = " ".join(background_parts)

        # 建议列表
        suggestions = []
        if topic.feasibility.score >= 7:
            suggestions.append("建议优先考虑此选题")
        if topic.risks:
            suggestions.append("需要提前规划可能的风险应对策略")
        suggestions.append("可以先做最小可行原型验证核心假设")

        # 构建 TopicAnalysis
        analysis = TopicAnalysis(
            background=background,
            advantages=advantages,
            risks=topic.risks or [],
            suggestions=suggestions
        )

        # 生成 TopicItem
        topics.append(TopicItem(
            id=f"topic_{idx}",
            title=topic.topic_name,
            summary=topic.description,
            fit_reason=fit_reason,
            analysis=analysis,
            required_roles=required_roles,
            missing_roles=missing_roles,
            recruitment_post=topic.recruitment_copy
        ))

    return GenerateResponse(topics=topics)
