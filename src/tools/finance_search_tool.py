"""
CrewAI 自定义工具 — 财务知识库 RAG 检索工具
供 Agent 调用，返回最相关文档片段 + 来源元数据
"""
import json
import logging
from typing import Type, Optional

from crewai.tools import BaseTool
from pydantic import BaseModel, Field
from langchain_milvus import Milvus

from src.rag.indexer import load_index
from src.config import TOP_K

# 配置日志
logger = logging.getLogger(__name__)

# 模块级缓存：避免每次搜索重新加载索引
_vectorstore: Optional[Milvus] = None


def _get_vectorstore() -> Milvus:
    """获取向量库实例（带缓存）"""
    global _vectorstore
    if _vectorstore is None:
        _vectorstore = load_index()
    return _vectorstore


class FinanceSearchInput(BaseModel):
    query: str = Field(description="用自然语言描述要查询的财务问题或关键词，如预算执行、费用报销、成本分析等")


class FinanceSearchTool(BaseTool):
    name: str = "财务知识库检索"
    description: str = (
        "检索公司财务知识库，获取与问题相关的财务制度、预算规定、费用标准等文档。"
        "输入自然语言问题，返回最相关的财务文档片段及其来源（文档类型、期间、部门）。"
        "当需要查找财务制度、预算标准、费用报销规定、成本控制要求时使用此工具。"
    )
    args_schema: Type[BaseModel] = FinanceSearchInput

    def _run(self, query: str) -> str:
        try:
            vectorstore = _get_vectorstore()
            results = vectorstore.similarity_search_with_score(query, k=TOP_K)

            if not results:
                return "知识库中未找到相关财务内容，请换关键词重试或咨询财务部门。"

            output_parts = []
            for i, (doc, score) in enumerate(results, 1):
                meta = doc.metadata
                doc_type  = meta.get("doc_type", "未知类型")
                period    = meta.get("period", "未知期间")
                dept      = meta.get("department", "未知部门")
                filename  = meta.get("source", "未知文件")
                relevance = round((1 - score) * 100, 1)  # 转换为相关度百分比

                # 文档类型中文映射
                type_map = {
                    "budget": "预算文件",
                    "final_account": "决算文件",
                    "financial_statement": "财务报表",
                    "voucher": "凭证",
                    "ledger": "账簿",
                    "cost_report": "成本报告",
                    "expense_report": "费用报告",
                    "revenue_report": "收入报告",
                    "audit_report": "审计报告",
                    "tax_report": "税务报告",
                    "cashflow": "现金流报告",
                    "balance_sheet": "资产负债表",
                    "income_statement": "损益表",
                }
                doc_type_cn = type_map.get(doc_type, doc_type)

                part = (
                    f"【来源 {i}】相关度: {relevance}%\n"
                    f"文件: {filename} | 类型: {doc_type_cn} | "
                    f"期间: {period} | 部门: {dept}\n"
                    f"内容:\n{doc.page_content}\n"
                    f"{'─' * 60}"
                )
                output_parts.append(part)

            return "\n\n".join(output_parts)

        except Exception as e:
            logger.exception("Finance search failed")
            return "检索过程中发生错误，请联系管理员或确认知识库已完成初始化。"
