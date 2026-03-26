#!/usr/bin/env python3
"""
HCL Test Phase 1 - AI Project Topic Generator
主程序入口
"""

import argparse
import datetime
from ai_client import AIClient
from utils import read_team_files, save_result
from workflow_onepass import run_onepass
from workflow_stepbystep import run_stepbystep


def main():
    parser = argparse.ArgumentParser(
        description="AI项目选题生成和招新文案撰写"
    )
    parser.add_argument(
        "--workflow", "-w",
        choices=["onepass", "stepbystep"],
        default="stepbystep",
        help="工作流类型: onepass(一次性生成) 或 stepbystep(分步生成) (默认: stepbystep)"
    )
    parser.add_argument(
        "--input-dir", "-i",
        default="data",
        help="输入数据目录 (默认: data)"
    )
    parser.add_argument(
        "--output-dir", "-o",
        default="results",
        help="输出结果目录 (默认: results)"
    )
    parser.add_argument(
        "--output-name", "-n",
        default=None,
        help="输出文件名前缀 (默认: 时间戳)"
    )
    args = parser.parse_args()

    # 读取输入文件
    print(f"读取输入文件从目录: {args.input_dir}")
    input_text = read_team_files(args.input_dir)
    if not input_text.strip():
        print(f"错误: 目录 {args.input_dir} 中没有找到有效的 .txt 文件")
        print("请将团队信息文件放入该目录后重试")
        exit(1)
    print(f"读取到 {len(input_text)} 字符的输入内容")

    # 初始化AI客户端
    print("初始化AI客户端...")
    ai_client = AIClient()

    # 运行工作流
    print(f"使用 {args.workflow} 工作流开始处理...")
    if args.workflow == "onepass":
        result = run_onepass(input_text, ai_client)
    else:
        result = run_stepbystep(input_text, ai_client)

    # 保存结果
    if args.output_name is None:
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        output_name = timestamp
    else:
        output_name = args.output_name

    json_path, md_path = save_result(result, output_name, args.workflow, args.output_dir)

    print("\n处理完成!")
    print(f"结果文件:")
    print(f"  {json_path}")
    print(f"  {md_path}")


if __name__ == "__main__":
    main()
