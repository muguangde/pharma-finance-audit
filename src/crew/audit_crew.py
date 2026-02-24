"""
CrewAI Crew 编排
三步流水线：
  Task 1 (财务审计专家)  → 检索 + 分析问题
  Task 2 (合规核查员)   → 验证引用 + 补充风险点
  Task 3 (报告生成专员) → 生成结构化报告
"""
import time
from typing import Tuple, Optional
from datetime import datetime

from crewai import Crew, Task, Process

from src.agents.agents import (
    create_finance_auditor,
    create_compliance_validator,
    create_report_generator,
)


def run_finance_audit(
    user_question: str,
    audit_period: str = "quarterly",
    generate_report: bool = False,
) -> Tuple[str, float, Optional[str]]:
    """
    执行财务审计 Crew
    返回: (最终答案, 耗时秒数, 报告内容)
    """
    finance_auditor = create_finance_auditor()
    compliance_validator = create_compliance_validator()
    report_generator = create_report_generator() if generate_report else None

    # 确定审计期间描述
    period_desc = "季度" if audit_period == "quarterly" else "月度"

    # Task 1: 财务审计专家检索并分析
    task_analyze = Task(
        description=(
            f"用户问题：{user_question}\n\n"
            f"审计期间：{period_desc}财务检查\n"
            "请使用财务知识库检索工具查找相关内容，"
            "并使用合规检查工具进行分析。\n"
            "分析要求：\n"
            "1. 识别问题类型（预算偏差/费用异常/合规验证等）\n"
            "2. 检索相关的财务制度和标准\n"
            "3. 执行具体的检查分析\n"
            "4. 给出初步结论和建议\n"
            "回答格式要求：\n"
            "1. 问题概述（1-2句话）\n"
            "2. 详细分析（引用具体制度条款）\n"
            "3. 风险提示（如有）\n"
            "4. 来源清单（格式：[制度名称 §章节] [文件名]）"
        ),
        expected_output=(
            "一份结构化的财务审计分析，包含：问题概述、详细分析、"
            "风险提示和完整的来源引用列表"
        ),
        agent=finance_auditor,
    )

    # Task 2: 合规核查员验证
    task_validate = Task(
        description=(
            "请核查上一步财务审计专家给出的分析：\n"
            "1. 验证所有引用的制度条款和文件来源是否准确\n"
            "2. 检查是否有遗漏的合规风险点\n"
            "3. 评估分析结论的合理性\n"
            "4. 如有问题，在回答末尾添加【核查说明】\n"
            "5. 如引用完整准确，输出原答案并在末尾添加【✅ 合规核查通过】"
        ),
        expected_output="经过核查的最终分析，包含核查状态标注",
        agent=compliance_validator,
        context=[task_analyze],
    )

    tasks = [task_analyze, task_validate]

    # Task 3: 报告生成（可选）
    if generate_report and report_generator:
        task_report = Task(
            description=(
                "请基于前面的审计分析结果，生成一份结构化的财务审计报告。\n"
                "报告格式要求：\n"
                "═══════════════════════════════════════════════\n"
                "              财务审计报告\n"
                "═══════════════════════════════════════════════\n"
                "报告编号：[自动生成]\n"
                f"报告日期：{datetime.now().strftime('%Y年%m月%d日')}\n"
                "审计期间：[期间]\n"
                "───────────────────────────────────────────────\n"
                "一、检查概述\n"
                "[概述内容]\n"
                "───────────────────────────────────────────────\n"
                "二、发现问题\n"
                "[问题列表]\n"
                "───────────────────────────────────────────────\n"
                "三、风险评估\n"
                "[风险等级和说明]\n"
                "───────────────────────────────────────────────\n"
                "四、整改建议\n"
                "[建议措施]\n"
                "───────────────────────────────────────────────\n"
                "五、依据文件\n"
                "[引用的制度文件列表]\n"
                "═══════════════════════════════════════════════\n"
            ),
            expected_output="一份格式规范、内容完整的财务审计报告",
            agent=report_generator,
            context=[task_validate],
        )
        tasks.append(task_report)

    crew = Crew(
        agents=[finance_auditor, compliance_validator] + ([report_generator] if generate_report and report_generator else []),
        tasks=tasks,
        process=Process.sequential,
        verbose=False,
    )

    start = time.time()
    result = crew.kickoff()
    elapsed = round(time.time() - start, 2)

    return str(result), elapsed, None


def run_quick_check(user_question: str) -> Tuple[str, float]:
    """
    快速检查模式 - 仅执行审计分析
    返回: (最终答案, 耗时秒数)
    """
    result, elapsed, _ = run_finance_audit(
        user_question,
        audit_period="quarterly",
        generate_report=False,
    )
    return result, elapsed


def run_full_audit(
    user_question: str,
    audit_period: str = "quarterly",
) -> Tuple[str, float, str]:
    """
    完整审计模式 - 包含报告生成
    返回: (最终答案, 耗时秒数, 报告内容)
    """
    result, elapsed, report = run_finance_audit(
        user_question,
        audit_period=audit_period,
        generate_report=True,
    )
    # 如果生成了报告，result 本身就是报告内容
    return result, elapsed, result
