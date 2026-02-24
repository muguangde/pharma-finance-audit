#!/usr/bin/env python
"""
药企财务智能检查系统 - 功能演示脚本
演示预算偏差分析、费用异常检测、合规性验证等核心功能
"""
import json
import sys
from pathlib import Path

# 添加项目根目录到路径
ROOT = Path(__file__).parent
sys.path.insert(0, str(ROOT))

from src.tools.compliance_check_tool import ComplianceCheckTool

def print_header(title):
    print("\n" + "=" * 70)
    print(f"  {title}")
    print("=" * 70)

def print_section(title):
    print("\n" + "-" * 50)
    print(f"  >>> {title}")
    print("-" * 50)

def demo_budget_deviation():
    """演示预算偏差分析功能"""
    print_header("📊 功能一：预算偏差分析")
    
    tool = ComplianceCheckTool()
    
    # 场景1: 正常预算执行
    print_section("场景1: 预算执行正常 (偏差3%)")
    result = tool._run(
        check_type="budget_deviation",
        data=json.dumps({
            "budget": 100000,
            "actual": 103000,
            "subject": "办公费用",
            "department": "行政部"
        }, ensure_ascii=False)
    )
    print(result)
    
    # 场景2: 预算警告
    print_section("场景2: 预算偏差警告 (偏差18%)")
    result = tool._run(
        check_type="budget_deviation",
        data=json.dumps({
            "budget": 100000,
            "actual": 118000,
            "subject": "市场推广费",
            "department": "市场部"
        }, ensure_ascii=False)
    )
    print(result)
    
    # 场景3: 严重超支
    print_section("场景3: 严重预算超支 (偏差30%)")
    result = tool._run(
        check_type="budget_deviation",
        data=json.dumps({
            "budget": 200000,
            "actual": 260000,
            "subject": "研发设备",
            "department": "研发部"
        }, ensure_ascii=False)
    )
    print(result)

def demo_expense_anomaly():
    """演示费用异常检测功能"""
    print_header("🔍 功能二：费用异常检测")
    
    tool = ComplianceCheckTool()
    
    # 场景1: 正常费用
    print_section("场景1: 正常费用 (同比变化11%)")
    result = tool._run(
        check_type="expense_anomaly",
        data=json.dumps({
            "amount": 5000,
            "expense_type": "办公用品",
            "period": "2024Q3",
            "historical_avg": 4500
        }, ensure_ascii=False)
    )
    print(result)
    
    # 场景2: 异常费用
    print_section("场景2: 严重异常费用 (80万业务招待费)")
    result = tool._run(
        check_type="expense_anomaly",
        data=json.dumps({
            "amount": 800000,
            "expense_type": "业务招待费",
            "period": "2024Q3",
            "historical_avg": 100000
        }, ensure_ascii=False)
    )
    print(result)

def demo_compliance_verify():
    """演示合规性验证功能"""
    print_header("📋 功能三：合规性验证")
    
    tool = ComplianceCheckTool()
    
    # 场景1: 合规报销
    print_section("场景1: 合规报销单")
    result = tool._run(
        check_type="compliance_verify",
        data=json.dumps({
            "doc_type": "费用报销单",
            "amount": 5000,
            "approver": "张经理",
            "date": "2024-09-15",
            "attachments": ["发票"]
        }, ensure_ascii=False)
    )
    print(result)
    
    # 场景2: 不合规报销
    print_section("场景2: 不合规付款申请 (缺少审批人和附件)")
    result = tool._run(
        check_type="compliance_verify",
        data=json.dumps({
            "doc_type": "付款申请",
            "amount": 150000,
            "approver": "",
            "date": "2024-09-15",
            "attachments": []
        }, ensure_ascii=False)
    )
    print(result)
    
    # 场景3: 大额支出
    print_section("场景3: 大额支出 (50万需总经理审批)")
    result = tool._run(
        check_type="compliance_verify",
        data=json.dumps({
            "doc_type": "合同付款",
            "amount": 500000,
            "approver": "王经理",
            "date": "2024-09-01",
            "attachments": []
        }, ensure_ascii=False)
    )
    print(result)

def demo_period_comparison():
    """演示期间对比分析功能"""
    print_header("📈 功能四：期间对比分析")
    
    tool = ComplianceCheckTool()
    
    print_section("Q3 vs Q2 费用对比")
    result = tool._run(
        check_type="period_comparison",
        data=json.dumps({
            "subject": "研发费用",
            "current_period": {"amount": 580000, "period": "2024Q3"},
            "previous_period": {"amount": 500000, "period": "2024Q2"}
        }, ensure_ascii=False)
    )
    print(result)

def main():
    """主演示流程"""
    print("\n" + "█" * 70)
    print("█" + " " * 68 + "█")
    print("█" + "  💰 药企财务智能检查系统 - 功能演示".center(60) + "  █")
    print("█" + " " * 68 + "█")
    print("█" + "  基于 CrewAI + RAG 的智能财务审计 POC 系统".center(54) + "  █")
    print("█" + " " * 68 + "█")
    print("█" * 70)
    
    print("\n📌 系统核心功能:")
    print("   1. 预算执行分析 - 自动分析预算偏差，识别超支风险")
    print("   2. 费用异常检测 - 智能检测费用异常，预警潜在问题")
    print("   3. 合规性验证   - 自动核查财务合规性，确保制度执行")
    print("   4. 期间对比分析 - 对比不同期间财务数据，发现趋势")
    
    # 演示各项功能
    demo_budget_deviation()
    demo_expense_anomaly()
    demo_compliance_verify()
    demo_period_comparison()
    
    # 总结
    print_header("📊 演示总结")
    print("""
  ✅ 预算偏差分析:
     - 自动计算预算偏差率
     - 智能风险评估 (正常/关注/警告/严重)
     - 提供针对性整改建议

  ✅ 费用异常检测:
     - 金额阈值检测
     - 历史同比分析
     - 异常预警提示

  ✅ 合规性验证:
     - 审批人签字检查
     - 业务日期验证
     - 附件材料核查
     - 大额支出审批权限提醒

  ✅ 期间对比分析:
     - 环比/同比变化计算
     - 趋势判断和可视化

  📌 技术架构:
     - CrewAI 多Agent协作
     - RAG 检索增强生成
     - Milvus Lite 向量数据库
     - HuggingFace Embeddings
     - Streamlit Web界面
    """)
    
    print("\n" + "=" * 70)
    print("  🎉 演示完成！")
    print("=" * 70 + "\n")

if __name__ == "__main__":
    main()
