from typing import List

from pydantic import BaseModel


class GenerateRequest(BaseModel):
    course_context: str
    team_status: str
    interest_direction: str
    constraints: str = ""
    extra_notes: str = ""


class RoleSkill(BaseModel):
    role: str
    skills: List[str]


class TopicAnalysis(BaseModel):
    background: str
    advantages: List[str]
    risks: List[str]
    suggestions: List[str]


class TopicItem(BaseModel):
    id: str
    title: str
    summary: str
    fit_reason: str
    analysis: TopicAnalysis
    required_roles: List[RoleSkill]
    missing_roles: List[str]
    recruitment_post: str


class GenerateResponse(BaseModel):
    topics: List[TopicItem]

