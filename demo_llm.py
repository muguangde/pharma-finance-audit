#!/usr/bin/env python
"""
药企财务智能检查系统 - LLM 调用演示
使用阿里云通义千问 API 进行财务分析
"""
import sys
from pathlib import Path

ROOT = Path(__file__).parent
sys.path.insert(0, str(ROOT))

from dotenv import load_dotenv
load_dotenv(ROOT / ".env")

import json
from datetime import datetime

# 直接使用 OpenAI 兼容接口调用阿里云通义千问
from openai import OpenAI
from src.config import OPENAI_API_KEY, OPENAI_API_BASE, LLM_MODEL

def print_header(title):
    print("\n" + "=" * 70)
    print(f"  {title}")
    print("=" * 70)

def print_section(title):
    print("\n" + "-" * 50)
    print(f"  >>> {title}")
    print("-" * 50)

def get_llm_client():
    """获取LLM客户端"""
    return OpenAI(
        api_key=OPENAI_API_KEY,
        base_url=OPENAI_API_BASE,
    )

def call_llm(client, system_prompt: str, user_prompt: str) -> str:
    """调用LLM"""
    response = client.chat.completions.create(
        model=LLM_MODEL,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        temperature=0.1,
        max_tokens=2048,
    )
    return response.choices[0].message.content

def demo_budget_analysis(client):
    """演示预算偏差分析"""
    print_header("📊 功能一：预算偏差分析 (LLM增强)")
    
    system_prompt = """你是一位专业的药企财务审计专家，具有15年财务管理经验。
请基于以下财务制度规定进行分析：

【预算管理制度规定】
- 预算偏差在5%以内：正常
- 预算偏差在5%-10%：需要关注
- 预算偏差在10%-20%：警告级别，需提交偏差说明
- 预算偏差超过20%：严重级别，需立即整改并提交专项报告

请用中文回答，给出专业的分析意见。"""
    
    # 场景1
    print_section("场景1: 研发部Q3预算执行分析")
    user_prompt = """请分析以下预算执行情况：
部门：研发部
科目：研发设备采购
预算金额：200万元
实际金额：260万元

请给出：1)偏差率计算 2)风险等级判断 3)整改建议"""
    
    result = call_llm(client, system_prompt, user_prompt)
    print(result)

def demo_expense_analysis(client):
    """演示费用异常检测"""
    print_header("🔍 功能二：费用异常检测 (LLM增强)")
    
    system_prompt = """你是一位专业的药企财务审计专家，熟悉费用报销管理。
请基于以下规定进行分析：

【费用报销管理制度】
- 业务招待费：单笔超过50万元需要特别关注
- 同比变化超过50%：需要核实原因
- 同比变化超过100%：重点预警

请用中文回答，给出专业的分析意见。"""
    
    print_section("场景: 市场部业务招待费异常分析")
    user_prompt = """请分析以下费用是否异常：
费用类型：业务招待费
部门：市场部
期间：2024年Q3
当前金额：80万元
历史均值：10万元

请给出：1)同比变化率 2)异常判断 3)可能原因 4)核查建议"""
    
    result = call_llm(client, system_prompt, user_prompt)
    print(result)

def demo_compliance_check(client):
    """演示合规性验证"""
    print_header("📋 功能三：合规性验证 (LLM增强)")
    
    system_prompt = """你是一位专业的药企财务合规审核员，熟悉财务审批流程。
请基于以下规定进行审核：

【财务审批权限制度】
- 10万元以下：部门经理审批
- 10万-50万元：财务总监审批
- 50万元以上：总经理审批

报销单据必备要素：
1. 审批人签字
2. 业务日期
3. 相关附件（发票、合同等）

请用中文回答，给出专业的审核意见。"""
    
    print_section("场景: 大额付款申请合规审核")
    user_prompt = """请审核以下付款申请的合规性：
文档类型：合同付款
金额：50万元
审批人：王经理（部门经理）
业务日期：2024-09-01
附件：无

请给出：1)合规性检查结果 2)存在的问题 3)整改建议"""
    
    result = call_llm(client, system_prompt, user_prompt)
    print(result)

def demo_audit_report(client):
    """演示审计报告生成"""
    print_header("📝 功能四：审计报告生成 (LLM)")
    
    system_prompt = """你是一位专业的财务报告撰写专家，请生成一份结构化的财务审计报告。
报告应包含：检查概述、发现问题、风险评估、整改建议等部分。
请使用专业的财务术语，格式规范。"""
    
    print_section("生成Q3财务审计报告")
    user_prompt = f"""请基于以下信息生成一份财务审计报告：

审计期间：2024年Q3
审计范围：研发部、市场部

发现问题：
1. 研发部研发设备预算偏差30%，超支60万元
2. 市场部业务招待费同比上涨700%，达80万元

请生成完整的审计报告，报告日期：{datetime.now().strftime('%Y年%m月%d日')}"""
    
    result = call_llm(client, system_prompt, user_prompt)
    print(result)

def main():
    """主演示流程"""
    print("\n" + "█" * 70)
    print("█" + " " * 68 + "█")
    print("█" + "  💰 药企财务智能检查系统 - LLM调用演示".center(56) + "  █")
    print("█" + " " * 68 + "█")
    print("█" + "  使用阿里云通义千问 API (qwen-plus)".center(54) + "  █")
    print("█" + " " * 68 + "█")
    print("█" * 70)
    
    print(f"\n📌 LLM配置:")
    print(f"   API Base: {OPENAI_API_BASE}")
    print(f"   Model: {LLM_MODEL}")
    
    # 初始化客户端
    client = get_llm_client()
    
    # 演示各项功能
    demo_budget_analysis(client)
    demo_expense_analysis(client)
    demo_compliance_check(client)
    demo_audit_report(client)
    
    # 保存结果
    print_header("📊 演示完成")
    print("""
  ✅ 已演示功能:
     1. 预算偏差分析 - LLM智能分析
     2. 费用异常检测 - LLM推理判断
     3. 合规性验证   - LLM规则应用
     4. 审计报告生成 - LLM内容生成

  📌 技术说明:
     - 使用阿里云通义千问 (qwen-plus) 作为LLM
     - 通过OpenAI兼容接口调用
     - System Prompt注入财务制度知识
     - 支持多轮对话和上下文理解
    """)
    
    print("\n" + "=" * 70)
    print("  🎉 LLM演示完成！")
    print("=" * 70 + "\n")

if __name__ == "__main__":
    main()
