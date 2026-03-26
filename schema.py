"""
Output schema definition
结构化输出定义，前端可以直接消费
"""

from typing import List, Dict, Optional
from dataclasses import dataclass, asdict
import json


@dataclass
class RequiredSkill:
    """所需技能"""
    skill_name: str
    description: str = ""


@dataclass
class RequiredRole:
    """所需角色"""
    role_name: str
    description: str
    required_skills: List[RequiredSkill]
    is_filled: bool = False  # 是否已被现有团队成员填补


@dataclass
class Feasibility:
    """可行性分析"""
    score: int  # 1-10分
    analysis: str


@dataclass
class ProjectTopic:
    """项目选题"""
    topic_name: str
    description: str
    feasibility: Feasibility
    difficulty: int  # 1-10分
    innovation: int  # 1-10分
    scope: str  # 项目范围描述
    risks: List[str]
    required_roles: List[RequiredRole]
    recruitment_copy: str  # 招新文案


@dataclass
class AnalysisResult:
    """整体分析结果"""
    original_input: str  # 原始输入内容
    project_background: str  # 提取的项目背景
    team_info: List[Dict]  # 现有团队信息
    topics: List[ProjectTopic]  # 生成的选题列表
    workflow_type: str  # onepass 或 stepbystep

    def to_json(self, indent: int = 2) -> str:
        """转换为JSON字符串"""
        return json.dumps(asdict(self), ensure_ascii=False, indent=indent)

    def to_markdown(self) -> str:
        """转换为Markdown格式"""
        md = f"# 项目选题分析报告\n\n"
        md += f"**工作流类型**: {'一次性生成' if self.workflow_type == 'onepass' else '分步生成'}\n\n"

        md += "## 项目背景\n\n"
        md += self.project_background + "\n\n"

        md += "## 现有团队\n\n"
        for i, member in enumerate(self.team_info, 1):
            md += f"{i}. **{member.get('name', '未命名')}** - {member.get('role', '无角色')}\n"
            if member.get('skills'):
                md += f"   - 技能: {', '.join(member['skills'])}\n"
        md += "\n"

        for idx, topic in enumerate(self.topics, 1):
            md += f"---\n\n"
            md += f"## 选题 {idx}: {topic.topic_name}\n\n"
            md += f"**描述**: {topic.description}\n\n"
            md += f"**可行性**: {topic.feasibility.score}/10\n"
            md += f"{topic.feasibility.analysis}\n\n"
            md += f"**难度**: {topic.difficulty}/10 | **创新性**: {topic.innovation}/10\n\n"
            md += f"**项目范围**: {topic.scope}\n\n"
            if topic.risks:
                md += "**潜在风险**:\n"
                for risk in topic.risks:
                    md += f"- {risk}\n"
                md += "\n"
            md += "**所需角色**:\n"
            for role in topic.required_roles:
                status = "✅ 已填补" if role.is_filled else "🔍 空缺"
                md += f"- **{role.role_name}** ({status})\n"
                md += f"  - {role.description}\n"
                if role.required_skills:
                    md += f"  - 技能要求: {', '.join(s.skill_name for s in role.required_skills)}\n"
            md += "\n"
            md += "## 招新文案\n\n"
            md += topic.recruitment_copy + "\n\n"

        return md


def dict_to_result(data: Dict) -> AnalysisResult:
    """将字典转换为AnalysisResult对象"""
    # 这里简化处理，直接返回对象
    # 实际使用时需要更完整的类型转换
    return AnalysisResult(**data)
