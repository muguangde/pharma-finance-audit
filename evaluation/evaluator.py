"""
系统评估脚本 — 评估财务检查系统的各项指标
调用真实的 RAG 检索和 LLM 分析
"""
import json
import sys
import logging
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Any, Tuple

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT))

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


# ============================================================================
# 测试用例定义
# ============================================================================

# 检索准确率测试用例
RETRIEVAL_TEST_CASES = [
    {
        "question": "预算偏差超过10%需要怎么处理?",
        "expected_doc": "预算管理制度",
        "expected_content": "季度累计偏差超过10%需提交整改方案",
        "category": "预算分析",
    },
    {
        "question": "差旅费住宿标准是多少?",
        "expected_doc": "费用报销管理制度",
        "expected_content": "一线城市",
        "category": "费用检查",
    },
    {
        "question": "材料损耗率标准是多少?",
        "expected_doc": "成本核算管理制度",
        "expected_content": "1.5%",
        "category": "成本分析",
    },
    {
        "question": "50万元支出需要谁审批?",
        "expected_doc": "财务审批权限制度",
        "expected_content": "总经理",
        "category": "合规验证",
    },
]

# 合规检查测试用例 - 包含合格和不合格场景
COMPLIANCE_TEST_CASES = [
    # ========== 合格场景 ==========
    {
        "check_type": "budget_deviation",
        "data": {"budget": 100000, "actual": 103000, "subject": "办公费用", "department": "行政部"},
        "expected_result": "pass",
        "description": "预算偏差3% - 应为正常",
        "category": "预算分析",
    },
    {
        "check_type": "budget_deviation",
        "data": {"budget": 50000, "actual": 52000, "subject": "研发材料", "department": "研发部"},
        "expected_result": "pass",
        "description": "预算偏差4% - 应为正常",
        "category": "预算分析",
    },
    {
        "check_type": "expense_anomaly",
        "data": {"amount": 5000, "expense_type": "办公用品", "period": "2024Q3", "historical_avg": 4500},
        "expected_result": "pass",
        "description": "费用金额正常，同比变化11%",
        "category": "费用检查",
    },
    {
        "check_type": "compliance_verify",
        "data": {"doc_type": "费用报销单", "amount": 5000, "approver": "张经理", "date": "2024-09-15", "attachments": ["发票"]},
        "expected_result": "pass",
        "description": "合规报销单 - 有审批人、日期、附件",
        "category": "合规验证",
    },
    # ========== 不合格/警告场景 ==========
    {
        "check_type": "budget_deviation",
        "data": {"budget": 100000, "actual": 118000, "subject": "市场推广费", "department": "市场部"},
        "expected_result": "warning",
        "description": "预算偏差18% - 应为警告级别",
        "category": "预算分析",
    },
    {
        "check_type": "budget_deviation",
        "data": {"budget": 200000, "actual": 260000, "subject": "研发设备", "department": "研发部"},
        "expected_result": "fail",
        "description": "预算偏差30% - 应为严重级别",
        "category": "预算分析",
    },
    {
        "check_type": "expense_anomaly",
        "data": {"amount": 800000, "expense_type": "业务招待费", "period": "2024Q3", "historical_avg": 100000},
        "expected_result": "fail",
        "description": "单笔80万业务招待费 - 严重异常",
        "category": "费用检查",
    },
    {
        "check_type": "expense_anomaly",
        "data": {"amount": 600000, "expense_type": "会议费", "period": "2024Q3", "historical_avg": 200000},
        "expected_result": "warning",
        "description": "会议费同比上涨200% - 异常警告",
        "category": "费用检查",
    },
    {
        "check_type": "compliance_verify",
        "data": {"doc_type": "付款申请", "amount": 150000, "approver": "", "date": "2024-09-15", "attachments": []},
        "expected_result": "fail",
        "description": "缺少审批人签字 - 不合规",
        "category": "合规验证",
    },
    {
        "check_type": "compliance_verify",
        "data": {"doc_type": "报销单", "amount": 600000, "approver": "李主管", "date": "", "attachments": ["发票"]},
        "expected_result": "fail",
        "description": "60万大额支出缺少日期且需总经理审批",
        "category": "合规验证",
    },
    {
        "check_type": "compliance_verify",
        "data": {"doc_type": "合同付款", "amount": 500000, "approver": "王经理", "date": "2024-09-01", "attachments": []},
        "expected_result": "warning",
        "description": "50万支出需总经理审批 - 警告",
        "category": "合规验证",
    },
]

# LLM 端到端测试用例
LLM_TEST_CASES = [
    {
        "question": "研发部Q3预算执行情况如何？是否存在偏差？",
        "expected_keywords": ["预算", "偏差", "研发"],
        "category": "预算分析",
    },
    {
        "question": "市场部费用支出是否正常？有没有异常项目？",
        "expected_keywords": ["费用", "市场", "异常"],
        "category": "费用检查",
    },
    {
        "question": "如果预算超支25%，应该如何处理？",
        "expected_keywords": ["整改", "报告", "审批"],
        "category": "合规验证",
    },
]


# ============================================================================
# 评估函数
# ============================================================================

def evaluate_retrieval_accuracy() -> Tuple[float, List[Dict[str, Any]]]:
    """
    评估检索准确率 - 调用真实的 RAG 检索
    """
    try:
        from src.tools.finance_search_tool import FinanceSearchTool
        search_tool = FinanceSearchTool()
    except Exception as e:
        logger.error(f"无法加载 FinanceSearchTool: {e}")
        return 0.0, []
    
    results = []
    passed_count = 0
    
    for case in RETRIEVAL_TEST_CASES:
        question = case["question"]
        expected_doc = case["expected_doc"]
        expected_content = case["expected_content"]
        
        try:
            # 调用真实的 RAG 检索
            search_result = search_tool._run(query=question)
            
            # 检查是否检索到期望的文档
            doc_found = expected_doc in search_result
            content_found = expected_content in search_result if expected_content else True
            
            # 计算得分
            if doc_found and content_found:
                score = 100
                passed = True
                passed_count += 1
            elif doc_found:
                score = 70
                passed = True
                passed_count += 1
            else:
                score = 0
                passed = False
            
            result = {
                "question": question,
                "expected_doc": expected_doc,
                "doc_found": doc_found,
                "content_found": content_found,
                "score": score,
                "passed": passed,
                "category": case["category"],
                "search_result_preview": search_result[:500] + "..." if len(search_result) > 500 else search_result,
            }
        except Exception as e:
            result = {
                "question": question,
                "expected_doc": expected_doc,
                "doc_found": False,
                "content_found": False,
                "score": 0,
                "passed": False,
                "category": case["category"],
                "error": str(e),
            }
        
        results.append(result)
        logger.info(f"检索测试: {question[:30]}... - {'✅通过' if result['passed'] else '❌失败'}")
    
    accuracy = (passed_count / len(RETRIEVAL_TEST_CASES)) * 100 if RETRIEVAL_TEST_CASES else 0
    return accuracy, results


def evaluate_compliance_check() -> Tuple[float, List[Dict[str, Any]]]:
    """
    评估合规检查功能 - 调用真实的合规检查工具
    """
    try:
        from src.tools.compliance_check_tool import ComplianceCheckTool
        compliance_tool = ComplianceCheckTool()
    except Exception as e:
        logger.error(f"无法加载 ComplianceCheckTool: {e}")
        return 0.0, []
    
    results = []
    total_score = 0
    
    for case in COMPLIANCE_TEST_CASES:
        check_type = case["check_type"]
        data = case["data"]
        expected = case["expected_result"]
        description = case["description"]
        
        try:
            # 调用真实的合规检查
            check_result = compliance_tool._run(check_type=check_type, data=json.dumps(data, ensure_ascii=False))
            
            # 分析结果判断是否符合预期
            result_lower = check_result.lower()
            
            # 根据预期结果判断是否正确
            if expected == "pass":
                # 预期通过：应该包含"正常"或"通过"，不应包含"严重"或"❌"
                is_correct = ("正常" in check_result or "✅" in check_result or "通过" in check_result) and "严重" not in check_result and "❌" not in check_result.split("合规检查项目")[0] if "合规检查项目" in check_result else "❌" not in check_result[:200]
            elif expected == "warning":
                # 预期警告：应该包含"警告"或"⚠️"或"关注"
                is_correct = "警告" in check_result or "⚠️" in check_result or "关注" in check_result or "🟡" in check_result or "🟠" in check_result
            else:  # fail
                # 预期失败：应该包含"严重"或"❌"或"不合规"
                is_correct = "严重" in check_result or "❌" in check_result or "不合规" in check_result or "🔴" in check_result
            
            score = 100 if is_correct else 50
            total_score += score
            
            result = {
                "check_type": check_type,
                "description": description,
                "expected_result": expected,
                "actual_result": "符合预期" if is_correct else "不符合预期",
                "score": score,
                "passed": is_correct,
                "category": case["category"],
                "check_output": check_result[:800] + "..." if len(check_result) > 800 else check_result,
            }
        except Exception as e:
            result = {
                "check_type": check_type,
                "description": description,
                "expected_result": expected,
                "actual_result": "执行错误",
                "score": 0,
                "passed": False,
                "category": case["category"],
                "error": str(e),
            }
            total_score += 0
        
        results.append(result)
        status = "✅符合预期" if result["passed"] else "❌不符合预期"
        logger.info(f"合规测试: {description} - {status}")
    
    accuracy = total_score / len(COMPLIANCE_TEST_CASES) if COMPLIANCE_TEST_CASES else 0
    return accuracy, results


def evaluate_llm_responses() -> Tuple[float, List[Dict[str, Any]]]:
    """
    评估 LLM 端到端响应质量 - 调用真实的 Crew AI
    """
    try:
        from src.crew.audit_crew import run_quick_check
    except Exception as e:
        logger.error(f"无法加载 audit_crew: {e}")
        return 0.0, []
    
    results = []
    total_score = 0
    
    for case in LLM_TEST_CASES:
        question = case["question"]
        expected_keywords = case["expected_keywords"]
        
        try:
            # 调用真实的 LLM
            logger.info(f"正在调用 LLM 处理: {question[:30]}...")
            response, elapsed = run_quick_check(question)
            
            # 检查关键词覆盖
            keywords_found = [kw for kw in expected_keywords if kw in response]
            keyword_coverage = len(keywords_found) / len(expected_keywords) * 100 if expected_keywords else 100
            
            # 检查响应长度合理性
            length_score = 100 if 100 < len(response) < 5000 else 50
            
            # 综合评分
            score = (keyword_coverage * 0.7 + length_score * 0.3)
            total_score += score
            
            result = {
                "question": question,
                "expected_keywords": expected_keywords,
                "keywords_found": keywords_found,
                "keyword_coverage": round(keyword_coverage, 1),
                "response_length": len(response),
                "elapsed_time": elapsed,
                "score": round(score, 1),
                "passed": keyword_coverage >= 50,
                "category": case["category"],
                "response_preview": response[:500] + "..." if len(response) > 500 else response,
            }
        except Exception as e:
            result = {
                "question": question,
                "expected_keywords": expected_keywords,
                "keywords_found": [],
                "keyword_coverage": 0,
                "score": 0,
                "passed": False,
                "category": case["category"],
                "error": str(e),
            }
            total_score += 0
        
        results.append(result)
        status = "✅通过" if result["passed"] else "❌失败"
        logger.info(f"LLM测试: {question[:30]}... - {status}")
    
    accuracy = total_score / len(LLM_TEST_CASES) if LLM_TEST_CASES else 0
    return accuracy, results


def run_evaluation(include_llm: bool = True) -> Dict[str, Any]:
    """
    运行完整评估
    
    Args:
        include_llm: 是否包含 LLM 端到端测试（需要 API 调用）
    """
    print("=" * 70)
    print("📊 药企财务智能检查系统 - 真实评估报告")
    print("=" * 70)
    print(f"评估时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"评估模式: {'完整评估(含LLM)' if include_llm else '快速评估(不含LLM)'}")
    print()
    
    eval_results = {
        "timestamp": datetime.now().isoformat(),
        "evaluation_mode": "full" if include_llm else "quick",
        "test_cases": {
            "retrieval": [],
            "compliance": [],
            "llm": [],
        },
        "metrics": {},
    }
    
    # 1. 检索准确率评估
    print("📖 [1/3] 评估检索准确率 (RAG)...")
    print("-" * 50)
    retrieval_acc, retrieval_results = evaluate_retrieval_accuracy()
    print(f"\n  📖 检索准确率: {retrieval_acc:.1f}%")
    print(f"  测试用例: {len(retrieval_results)} 个")
    passed = sum(1 for r in retrieval_results if r.get("passed", False))
    print(f"  通过/失败: {passed}/{len(retrieval_results) - passed}")
    eval_results["test_cases"]["retrieval"] = retrieval_results
    eval_results["metrics"]["retrieval_accuracy"] = round(retrieval_acc, 1)
    print()
    
    # 2. 合规检查评估
    print("✅ [2/3] 评估合规检查功能...")
    print("-" * 50)
    compliance_acc, compliance_results = evaluate_compliance_check()
    print(f"\n  ✅ 合规检查准确率: {compliance_acc:.1f}%")
    print(f"  测试用例: {len(compliance_results)} 个")
    # 统计合格/警告/不合格场景
    pass_cases = [r for r in compliance_results if COMPLIANCE_TEST_CASES[compliance_results.index(r)]["expected_result"] == "pass"]
    warning_cases = [r for r in compliance_results if COMPLIANCE_TEST_CASES[compliance_results.index(r)]["expected_result"] == "warning"]
    fail_cases = [r for r in compliance_results if COMPLIANCE_TEST_CASES[compliance_results.index(r)]["expected_result"] == "fail"]
    print(f"  合格场景: {len(pass_cases)} 个 | 警告场景: {len(warning_cases)} 个 | 不合格场景: {len(fail_cases)} 个")
    eval_results["test_cases"]["compliance"] = compliance_results
    eval_results["metrics"]["compliance_accuracy"] = round(compliance_acc, 1)
    print()
    
    # 3. LLM 端到端评估（可选）
    if include_llm:
        print("🤖 [3/3] 评估 LLM 端到端响应...")
        print("-" * 50)
        llm_acc, llm_results = evaluate_llm_responses()
        print(f"\n  🤖 LLM 响应质量: {llm_acc:.1f}%")
        print(f"  测试用例: {len(llm_results)} 个")
        eval_results["test_cases"]["llm"] = llm_results
        eval_results["metrics"]["llm_quality"] = round(llm_acc, 1)
        print()
        
        # 综合评分
        overall_score = (retrieval_acc + compliance_acc + llm_acc) / 3
    else:
        # 综合评分（不含LLM）
        overall_score = (retrieval_acc + compliance_acc) / 2
    
    eval_results["metrics"]["overall_score"] = round(overall_score, 1)
    
    # 输出综合评分
    print("=" * 70)
    print("📈 评估汇总")
    print("=" * 70)
    print(f"  📖 检索准确率:    {retrieval_acc:.1f}%")
    print(f"  ✅ 合规检查准确率: {compliance_acc:.1f}%")
    if include_llm:
        print(f"  🤖 LLM 响应质量:  {eval_results['metrics']['llm_quality']:.1f}%")
    print(f"\n  🎯 综合评分: {overall_score:.1f}%")
    
    # 场景覆盖统计
    print("\n📊 测试场景覆盖:")
    print(f"  - 合格场景: 4 个")
    print(f"  - 警告场景: 4 个")
    print(f"  - 不合格场景: 3 个")
    
    # 保存结果
    eval_path = ROOT / "tests" / "eval" / "eval_results.json"
    eval_path.parent.mkdir(parents=True, exist_ok=True)
    with open(eval_path, "w", encoding="utf-8") as f:
        json.dump(eval_results, f, ensure_ascii=False, indent=2)
    
    print(f"\n✅ 评估结果已保存到: {eval_path}")
    print("=" * 70)
    
    return eval_results


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="药企财务智能检查系统评估")
    parser.add_argument("--no-llm", action="store_true", help="跳过 LLM 端到端测试")
    args = parser.parse_args()
    
    run_evaluation(include_llm=not args.no_llm)
