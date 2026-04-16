#!/usr/bin/env python3
"""
HCI Test Phase 1 - FastAPI 服务端
提供项目选题生成和招新文案撰写API
"""

import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.schemas import GenerateRequest, GenerateResponse
from app.services.ai_service import generate_topic_package

# 创建 FastAPI 应用
app = FastAPI(
    title="HCI 项目选题生成器",
    description="AI 驱动的课程项目选题生成和招新文案撰写工具",
    version="1.0.0"
)

# 添加 CORS 中间件，允许前端跨域访问
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 生产环境中应该指定具体的域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def root():
    """根路径，返回API信息"""
    return {
        "message": "HCI 项目选题生成器 API",
        "version": "1.0.0",
        "endpoints": {
            "/generate": "POST - 生成项目选题和招新文案",
            "/health": "GET - 健康检查"
        }
    }


@app.get("/health")
def health():
    """健康检查端点"""
    return {"status": "ok"}


@app.post("/generate", response_model=GenerateResponse)
def generate(data: GenerateRequest):
    """
    生成项目选题和招新文案

    参数:
    - course_context: 课程背景描述
    - team_status: 团队现状描述
    - interest_direction: 兴趣方向
    - constraints: 约束条件（可选）
    - extra_notes: 额外备注（可选）

    返回:
    - topics: 生成的选题列表，每个选题包含详细分析、所需角色、招新文案等
    """
    return generate_topic_package(data)


if __name__ == "__main__":
    # 直接运行此文件时启动开发服务器
    uvicorn.run(
        "main_api:app",
        host="0.0.0.0",
        port=8000,
        reload=True,  # 开发模式下启用热重载
        log_level="info"
    )
