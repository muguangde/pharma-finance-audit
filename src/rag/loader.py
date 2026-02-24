"""
财务文档加载器 — 支持 PDF、Word、TXT、Excel 格式的财务文档
自动提取元数据：文档类型、期间、部门、版本等
"""
import os
import re
from pathlib import Path
from typing import List, Dict, Any

from langchain_core.documents import Document
from langchain_community.document_loaders import (
    PyPDFLoader,
    Docx2txtLoader,
    TextLoader,
    UnstructuredExcelLoader,
)
from langchain_text_splitters import RecursiveCharacterTextSplitter

from src.config import CHUNK_SIZE, CHUNK_OVERLAP


def _extract_finance_metadata(text: str, filename: str) -> Dict[str, Any]:
    """从文档内容和文件名提取财务文档元数据"""
    meta = {
        "filename": filename,
        "doc_type": "",
        "period": "",
        "department": "",
        "version": "",
        "fiscal_year": "",
    }

    # 从文件名提取文档类型
    doc_types = {
        "预算": "budget",
        "决算": "final_account",
        "报表": "financial_statement",
        "凭证": "voucher",
        "账簿": "ledger",
        "成本": "cost_report",
        "费用": "expense_report",
        "收入": "revenue_report",
        "审计": "audit_report",
        "税务": "tax_report",
        "现金流": "cashflow",
        "资产负债": "balance_sheet",
        "损益": "income_statement",
    }
    
    for cn_name, en_name in doc_types.items():
        if cn_name in filename:
            meta["doc_type"] = en_name
            break

    # 从文件名或内容提取期间信息
    # 匹配 2024年、2024-Q1、202401、2024年第一季度 等格式
    period_patterns = [
        (r"(\d{4})[年\-_](第?[一二三四1234])[季度Q]", "quarterly"),
        (r"(\d{4})[年\-_]?(\d{2})[月份]?", "monthly"),
        (r"(\d{4})[年度]?", "yearly"),
    ]
    
    for pattern, period_type in period_patterns:
        match = re.search(pattern, filename + text[:500])
        if match:
            meta["period"] = match.group(0)
            meta["fiscal_year"] = match.group(1) if match.groups() else ""
            break

    # 从内容提取部门信息
    dept_match = re.search(r"(?:部门|科室|分公司|事业部)[：:]\s*([^\n，,]+)", text[:1000])
    if dept_match:
        meta["department"] = dept_match.group(1).strip()

    # 从内容提取版本号
    ver_match = re.search(r"版本[号]?\s*[：:]\s*([Vv]?\d+\.?\d*)", text)
    if ver_match:
        meta["version"] = ver_match.group(1)

    return meta


def load_documents(finance_dir: str) -> List[Document]:
    """
    加载指定目录下所有财务文档，返回分块后的 Document 列表
    每个 chunk 携带完整元数据
    """
    finance_path = Path(finance_dir)
    if not finance_path.exists():
        raise FileNotFoundError(f"财务文档目录不存在: {finance_dir}")

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        separators=["\n\n", "\n", "。", "；", "，", " ", ""],
    )

    all_chunks: List[Document] = []
    supported_extensions = {".pdf", ".docx", ".doc", ".txt", ".xlsx", ".xls"}

    for file_path in finance_path.iterdir():
        suffix = file_path.suffix.lower()
        if suffix not in supported_extensions:
            continue

        try:
            if suffix == ".pdf":
                loader = PyPDFLoader(str(file_path))
            elif suffix in {".docx", ".doc"}:
                loader = Docx2txtLoader(str(file_path))
            elif suffix in {".xlsx", ".xls"}:
                loader = UnstructuredExcelLoader(str(file_path))
            else:
                loader = TextLoader(str(file_path), encoding="utf-8")

            raw_docs = loader.load()
            full_text = " ".join(d.page_content for d in raw_docs)
            base_meta = _extract_finance_metadata(full_text, file_path.name)

            chunks = splitter.split_documents(raw_docs)
            for i, chunk in enumerate(chunks):
                chunk.metadata.update(base_meta)
                chunk.metadata["chunk_index"] = i
                chunk.metadata["source"] = file_path.name

            all_chunks.extend(chunks)
            print(f"  ✅ {file_path.name}: {len(chunks)} chunks")

        except Exception as e:
            print(f"  ❌ 加载失败 {file_path.name}: {e}")

    print(f"\n共加载 {len(all_chunks)} 个文档块")
    return all_chunks
