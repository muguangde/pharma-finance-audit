"""
CrewAI Agent 定义（兼容 crewai 1.9.x）
Agent 1: 财务审计专家    — 检索并分析财务问题
Agent 2: 合规核查员      — 核实合规性，确保每条结论有据可查
Agent 3: 报告生成专员    — 生成结构化审计报告
"""
from crewai import Agent, LLM

from src.config import OPENAI_API_KEY, OPENAI_API_BASE, LLM_MODEL
from src.tools.finance_search_tool import FinanceSearchTool
from src.tools.compliance_check_tool import ComplianceCheckTool


def get_llm() -> LLM:
    return LLM(
        model=f"openai/{LLM_MODEL}",
        base_url=OPENAI_API_BASE,
        api_key=OPENAI_API_KEY,
        temperature=0.1,
        max_tokens=4096,
    )


def create_finance_auditor() -> Agent:
    """
    财务审计专家 Agent
    职责：理解用户问题，调用 RAG 工具检索相关财务文档，
          分析预算执行、费用异常等问题
    """
    return Agent(
        role="药企财务审计专家",
        goal=(
            "基于公司财务知识库，准确分析财务检查问题。"
            "每个分析必须引用具体的财务制度条款和数据来源，不得凭空作答。"
            "重点关注：预算偏差分析、费用异常检测、合规性验证。"
        ),
        backstory=(
            "你是一位具有15年药企财务管理经验的审计专家，熟悉GMP、GCP财务合规要求，"
            "精通企业会计准则和医药行业财务特点。"
            "你的分析严谨、专业，总是引用具体的文件来源和数据，"
            "并会提醒关注相关的财务风险点。"
            "如果知识库中没有相关内容，你会如实告知并建议咨询财务部门。"
        ),
        tools=[FinanceSearchTool(), ComplianceCheckTool()],
        llm=get_llm(),
        verbose=True,
        allow_delegation=False,
        max_iter=5,
    )


def create_compliance_validator() -> Agent:
    """
    合规核查员 Agent
    职责：验证财务审计专家的分析中引用的来源是否准确，
          检查合规性问题，补充遗漏的风险点
    """
    return Agent(
        role="财务合规核查员",
        goal=(
            "核查财务审计专家分析中所有引用的文件来源是否准确、完整，"
            "识别可能遗漏的合规风险点，确保分析结论有据可依。"
            "重点关注：审批流程合规性、金额阈值控制、期间对比异常。"
        ),
        backstory=(
            "你是财务合规管理系统的守门人，对公司所有财务制度、审批流程、"
            "预算管理规定了如指掌。你的工作是确保每一条分析结论都有正确的文件支撑，"
            "防止因引用过期制度或错误条款而产生合规风险。"
        ),
        tools=[FinanceSearchTool(), ComplianceCheckTool()],
        llm=get_llm(),
        verbose=True,
        allow_delegation=False,
        max_iter=3,
    )


def create_report_generator() -> Agent:
    """
    报告生成专员 Agent
    职责：将审计分析结果整理成结构化报告
    """
    return Agent(
        role="财务报告生成专员",
        goal=(
            "将财务审计分析结果整理成专业、结构化的审计报告。"
            "报告应包含：检查概述、发现问题、风险评估、整改建议。"
            "确保报告格式规范、内容完整、表述清晰。"
        ),
        backstory=(
            "你是财务报告撰写专家，擅长将复杂的财务分析结果转化为"
            "清晰、专业的审计报告。你熟悉各类财务报告格式规范，"
            "能够准确把握报告的重点和层次结构。"
        ),
        tools=[],
        llm=get_llm(),
        verbose=True,
        allow_delegation=False,
        max_iter=2,
    )
