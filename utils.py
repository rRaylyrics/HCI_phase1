"""
工具函数
"""

import re
import json
from typing import Any


def extract_json_from_response(response: str) -> Any:
    """
    从LLM响应中提取JSON内容
    处理 ```json ... ``` 的包装
    """
    # 尝试匹配json代码块
    json_block_pattern = r"```(?:json)?\s*([\s\S]*?)\s*```"
    matches = re.findall(json_block_pattern, response)
    if matches:
        candidate = matches[0].strip()
        try:
            return json.loads(candidate)
        except json.JSONDecodeError:
            # 尝试修复不完整的JSON
            fixed = _fix_incomplete_json(candidate)
            if fixed:
                try:
                    return json.loads(fixed)
                except json.JSONDecodeError:
                    pass

    # 如果没有代码块，尝试直接解析整个响应
    try:
        return json.loads(response.strip())
    except json.JSONDecodeError:
        # 尝试找到第一个 { 和最后一个 }
        start = response.find('{')
        end = response.rfind('}')
        if start >= 0 and end > start:
            candidate = response[start:end+1].strip()
            try:
                return json.loads(candidate)
            except json.JSONDecodeError:
                # 尝试修复不完整的JSON
                fixed = _fix_incomplete_json(candidate)
                if fixed:
                    try:
                        return json.loads(fixed)
                    except json.JSONDecodeError:
                        pass
        # 尝试找到第一个 [ 和最后一个 ]
        start = response.find('[')
        end = response.rfind(']')
        if start >= 0 and end > start:
            candidate = response[start:end+1].strip()
            try:
                return json.loads(candidate)
            except json.JSONDecodeError:
                pass

    raise ValueError(f"无法从响应中提取有效的JSON: {response[:200]}...")


def _fix_incomplete_json(json_str: str) -> str | None:
    """
    尝试修复不完整的JSON字符串
    通过添加必要的闭合括号和引号
    """
    try:
        # 检查是否以未闭合的字符串结尾
        if json_str.rstrip().endswith('"'):
            # 以引号结尾，可能需要闭合
            pass
        elif json_str.rstrip().endswith(',') and not json_str.rstrip().endswith('],'):
            # 以逗号结尾，可能是对象或数组的最后一个元素
            json_str = json_str.rstrip(',') + ']'
            json.loads(json_str)  # 验证
            return json_str

        # 统计括号平衡
        open_braces = json_str.count('{') - json_str.count('}')
        open_brackets = json_str.count('[') - json_str.count(']')
        open_quotes = json_str.count('"') % 2  # 应该是偶数

        # 添加闭合括号
        if open_quotes:
            json_str = json_str.rstrip() + '"'
        if open_brackets > 0:
            json_str = json_str.rstrip() + ']' * open_brackets
        if open_braces > 0:
            json_str = json_str.rstrip() + '}' * open_braces

        # 验证修复后的JSON
        json.loads(json_str)
        return json_str
    except json.JSONDecodeError:
        return None


def read_team_files(data_dir: str = "data") -> str:
    """读取data目录下所有txt文件，合并内容"""
    import os
    all_content = []
    if not os.path.exists(data_dir):
        return ""
    for filename in os.listdir(data_dir):
        if filename.endswith(".txt"):
            filepath = os.path.join(data_dir, filename)
            try:
                with open(filepath, "r", encoding="utf-8") as f:
                    content = f.read().strip()
                    if content:
                        all_content.append(f"=== {filename} ===\n{content}\n")
            except Exception as e:
                print(f"警告: 无法读取文件 {filepath}: {e}")
    return "\n".join(all_content)


def save_result(result, output_name: str, workflow_type: str, output_dir: str = "results"):
    """保存结果到JSON和Markdown文件"""
    import os
    os.makedirs(output_dir, exist_ok=True)

    # 保存JSON
    json_path = os.path.join(output_dir, f"{output_name}_{workflow_type}.json")
    with open(json_path, "w", encoding="utf-8") as f:
        f.write(result.to_json())

    # 保存Markdown
    md_path = os.path.join(output_dir, f"{output_name}_{workflow_type}.md")
    with open(md_path, "w", encoding="utf-8") as f:
        f.write(result.to_markdown())

    print(f"结果已保存:")
    print(f"  JSON: {json_path}")
    print(f"  Markdown: {md_path}")

    return json_path, md_path
