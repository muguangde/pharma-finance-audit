"""
CrewAI 自定义工具 — 财务合规检查工具
用于检查预算偏差、费用异常、合规性等问题
"""
import json
import logging
from typing import Type, Optional, List, Dict, Any
from datetime import datetime

from crewai.tools import BaseTool
from pydantic import BaseModel, Field

from src.config import BUDGET_DEVIATION_THRESHOLD, ANOMALY_AMOUNT_THRESHOLD

# 配置日志
logger = logging.getLogger(__name__)


class ComplianceCheckInput(BaseModel):
    check_type: str = Field(
        description="检查类型: budget_deviation(预算偏差), expense_anomaly(费用异常), "
                    "compliance_verify(合规验证), period_comparison(期间对比)"
    )
    data: str = Field(
        description="待检查的数据，JSON格式字符串，包含金额、科目、期间等信息"
    )


class ComplianceCheckTool(BaseTool):
    name: str = "财务合规检查"
    description: str = (
        "执行财务合规检查，包括预算偏差分析、费用异常检测、合规性验证等。"
        "输入检查类型和财务数据，返回检查结果和风险提示。"
        "当需要分析预算执行情况、发现异常费用、验证财务合规性时使用此工具。"
    )
    args_schema: Type[BaseModel] = ComplianceCheckInput

    def _run(self, check_type: str, data: str) -> str:
        try:
            # 解析输入数据
            try:
                data_dict = json.loads(data)
            except json.JSONDecodeError:
                return "❌ 数据格式错误：请提供有效的JSON格式数据"

            # 根据检查类型执行不同的检查逻辑
            if check_type == "budget_deviation":
                return self._check_budget_deviation(data_dict)
            elif check_type == "expense_anomaly":
                return self._check_expense_anomaly(data_dict)
            elif check_type == "compliance_verify":
                return self._check_compliance(data_dict)
            elif check_type == "period_comparison":
                return self._check_period_comparison(data_dict)
            else:
                return f"❌ 未知的检查类型: {check_type}"

        except Exception as e:
            logger.exception("Compliance check failed")
            return f"检查过程中发生错误: {str(e)}"

    def _check_budget_deviation(self, data: Dict[str, Any]) -> str:
        """检查预算偏差"""
        results = []
        results.append("📊 预算偏差分析报告")
        results.append("=" * 50)

        budget = float(data.get("budget", 0))
        actual = float(data.get("actual", 0))
        subject = data.get("subject", "未知科目")
        department = data.get("department", "未知部门")

        if budget == 0:
            return "❌ 预算金额不能为0"

        deviation = ((actual - budget) / budget) * 100
        deviation_abs = abs(deviation)

        results.append(f"部门: {department}")
        results.append(f"科目: {subject}")
        results.append(f"预算金额: ¥{budget:,.2f}")
        results.append(f"实际金额: ¥{actual:,.2f}")
        results.append(f"偏差率: {deviation:+.2f}%")

        # 风险评估
        if deviation_abs <= 5:
            risk_level = "🟢 正常"
            suggestion = "预算执行情况良好"
        elif deviation_abs <= BUDGET_DEVIATION_THRESHOLD:
            risk_level = "🟡 关注"
            suggestion = "建议关注预算执行情况"
        elif deviation_abs <= 20:
            risk_level = "🟠 警告"
            suggestion = "需要提交预算偏差说明"
        else:
            risk_level = "🔴 严重"
            suggestion = "需要立即整改并提交专项报告"

        results.append(f"风险等级: {risk_level}")
        results.append(f"建议: {suggestion}")

        # 趋势分析
        if deviation > 0:
            results.append(f"📈 超支金额: ¥{(actual - budget):,.2f}")
        else:
            results.append(f"📉 节约金额: ¥{(budget - actual):,.2f}")

        return "\n".join(results)

    def _check_expense_anomaly(self, data: Dict[str, Any]) -> str:
        """检查费用异常"""
        results = []
        results.append("🔍 费用异常检测报告")
        results.append("=" * 50)

        amount = float(data.get("amount", 0))
        expense_type = data.get("expense_type", "未知类型")
        period = data.get("period", "未知期间")
        historical_avg = float(data.get("historical_avg", amount))

        results.append(f"费用类型: {expense_type}")
        results.append(f"期间: {period}")
        results.append(f"当前金额: ¥{amount:,.2f}")
        results.append(f"历史均值: ¥{historical_avg:,.2f}")

        # 异常检测
        anomalies = []

        # 金额阈值检查
        if amount >= ANOMALY_AMOUNT_THRESHOLD * 10000:
            anomalies.append(f"单笔金额超过{ANOMALY_AMOUNT_THRESHOLD}万元阈值")

        # 历史对比
        if historical_avg > 0:
            change_rate = ((amount - historical_avg) / historical_avg) * 100
            results.append(f"同比变化: {change_rate:+.2f}%")

            if abs(change_rate) > 50:
                anomalies.append(f"同比变化超过50%，需关注原因")
            elif abs(change_rate) > 30:
                anomalies.append(f"同比变化超过30%，建议核查")

        # 输出异常结果
        if anomalies:
            results.append("\n⚠️ 发现异常:")
            for i, anomaly in enumerate(anomalies, 1):
                results.append(f"  {i}. {anomaly}")
            results.append("\n建议: 需要进一步核实费用明细和审批流程")
        else:
            results.append("\n✅ 未发现明显异常")

        return "\n".join(results)

    def _check_compliance(self, data: Dict[str, Any]) -> str:
        """合规性验证"""
        results = []
        results.append("📋 财务合规性验证报告")
        results.append("=" * 50)

        doc_type = data.get("doc_type", "未知类型")
        amount = float(data.get("amount", 0))
        approver = data.get("approver", "")
        date = data.get("date", "")
        attachments = data.get("attachments", [])

        compliance_items = []

        # 检查审批人
        if not approver:
            compliance_items.append(("❌", "缺少审批人签字"))
        else:
            compliance_items.append(("✅", f"审批人: {approver}"))

        # 检查日期
        if not date:
            compliance_items.append(("❌", "缺少业务日期"))
        else:
            compliance_items.append(("✅", f"业务日期: {date}"))

        # 检查附件
        if not attachments:
            compliance_items.append(("⚠️", "缺少附件材料"))
        else:
            compliance_items.append(("✅", f"附件数量: {len(attachments)}"))

        # 金额审批权限检查
        if amount >= 100000:
            compliance_items.append(("⚠️", "大额支出，需核实审批权限"))
        elif amount >= 500000:
            compliance_items.append(("⚠️", "超大额支出，需总经理审批"))

        results.append(f"文档类型: {doc_type}")
        results.append(f"金额: ¥{amount:,.2f}")
        results.append("\n合规检查项目:")
        for status, item in compliance_items:
            results.append(f"  {status} {item}")

        # 统计
        passed = sum(1 for s, _ in compliance_items if s == "✅")
        warnings = sum(1 for s, _ in compliance_items if s == "⚠️")
        failed = sum(1 for s, _ in compliance_items if s == "❌")

        results.append(f"\n统计: ✅ {passed}项通过 | ⚠️ {warnings}项警告 | ❌ {failed}项不通过")

        if failed > 0:
            results.append("\n🔴 存在合规问题，需要整改后重新提交")
        elif warnings > 0:
            results.append("\n🟡 基本合规，但有注意事项需要关注")
        else:
            results.append("\n🟢 合规性检查通过")

        return "\n".join(results)

    def _check_period_comparison(self, data: Dict[str, Any]) -> str:
        """期间对比分析"""
        results = []
        results.append("📈 期间对比分析报告")
        results.append("=" * 50)

        current_period = data.get("current_period", {})
        previous_period = data.get("previous_period", {})
        subject = data.get("subject", "整体财务")

        results.append(f"分析科目: {subject}")
        results.append("")

        current_amount = float(current_period.get("amount", 0))
        previous_amount = float(previous_period.get("amount", 0))

        results.append(f"本期金额: ¥{current_amount:,.2f}")
        results.append(f"上期金额: ¥{previous_amount:,.2f}")

        if previous_amount > 0:
            change = current_amount - previous_amount
            change_rate = (change / previous_amount) * 100

            results.append(f"变动金额: ¥{change:+,.2f}")
            results.append(f"变动率: {change_rate:+.2f}%")

            # 趋势判断
            if change_rate > 10:
                trend = "📈 上升趋势"
            elif change_rate < -10:
                trend = "📉 下降趋势"
            else:
                trend = "➡️ 基本持平"

            results.append(f"趋势: {trend}")

        return "\n".join(results)
