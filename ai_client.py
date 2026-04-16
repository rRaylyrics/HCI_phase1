"""
OpenAI-compatible API client
遵循要求：
- 通过环境变量配置
- 不使用 response_format=json_object
- 处理markdown代码块包装
- temperature=0.8
- 出错直接退出，不使用模板回退
"""

import os
import sys
from openai import OpenAI
from dotenv import load_dotenv
from utils import extract_json_from_response


class AIClient:
    def __init__(self):
        # 加载环境变量
        load_dotenv()

        self.api_key = os.getenv("OPENAI_API_KEY")
        self.base_url = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1")
        self.model_name = os.getenv("MODEL_NAME", "gpt-4o")

        if not self.api_key:
            print("错误: OPENAI_API_KEY 环境变量未设置")
            print("请创建 .env 文件并填写 OPENAI_API_KEY")
            sys.exit(1)

        try:
            self.client = OpenAI(
                api_key=self.api_key,
                base_url=self.base_url
            )
        except Exception as e:
            print(f"错误: 初始化AI客户端失败: {e}")
            sys.exit(1)

    def chat(self, prompt: str, system_prompt: str = None, max_tokens: int = None) -> str:
        """发送聊天请求，返回文本响应"""
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})

        try:
            kwargs = {
                "model": self.model_name,
                "messages": messages,
                "temperature": 0.8,
                "top_p": 0.95
            }
            # 如果指定了max_tokens，添加到参数中
            if max_tokens is not None:
                kwargs["max_tokens"] = max_tokens

            response = self.client.chat.completions.create(**kwargs)
            return response.choices[0].message.content.strip()
        except Exception as e:
            print(f"错误: API调用失败: {e}")
            sys.exit(1)

    def chat_json(self, prompt: str, system_prompt: str = None, max_tokens: int = 4000) -> any:
        """发送请求，自动提取并解析JSON"""
        response_text = self.chat(prompt, system_prompt, max_tokens)
        return extract_json_from_response(response_text)
