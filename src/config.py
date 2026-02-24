"""
药企财务检查系统配置模块
Configuration for Pharma Finance Audit System
"""
import os
from dotenv import load_dotenv

load_dotenv()

# ── LLM 配置 ───────────────────────────────────────────────────────
OPENAI_API_KEY  = os.getenv("OPENAI_API_KEY", "")
OPENAI_API_BASE = os.getenv("OPENAI_API_BASE", "https://api.openai.com/v1")
LLM_MODEL       = os.getenv("LLM_MODEL", "gpt-4o")

# ── Embedding 模型 ─────────────────────────────────────────────────
EMBEDDING_MODEL  = os.getenv("EMBEDDING_MODEL", "paraphrase-multilingual-MiniLM-L12-v2")

# ── 向量数据库 ─────────────────────────────────────────────────────
FINANCE_DATA_PATH = os.getenv("FINANCE_DATA_PATH", "./data/finance_docs")
MILVUS_URI        = os.getenv("MILVUS_URI", "./data/milvus_finance_audit.db")
COLLECTION_NAME   = os.getenv("COLLECTION_NAME", "pharma_finance_audit")

# ── RAG 参数 ──────────────────────────────────────────────────────
TOP_K         = int(os.getenv("TOP_K", 5))
CHUNK_SIZE    = int(os.getenv("CHUNK_SIZE", 500))
CHUNK_OVERLAP = int(os.getenv("CHUNK_OVERLAP", 60))

# ── 财务检查特定配置 ──────────────────────────────────────────────
# 检查周期
AUDIT_PERIOD_MONTHLY = "monthly"
AUDIT_PERIOD_QUARTERLY = "quarterly"

# 预算偏差阈值（百分比）
BUDGET_DEVIATION_THRESHOLD = float(os.getenv("BUDGET_DEVIATION_THRESHOLD", 10.0))

# 异常金额阈值（万元）
ANOMALY_AMOUNT_THRESHOLD = float(os.getenv("ANOMALY_AMOUNT_THRESHOLD", 50.0))

# ── 应用配置 ───────────────────────────────────────────────────────
APP_TITLE = os.getenv("APP_TITLE", "药企财务智能检查系统")
APP_VERSION = "1.0.0"

# ── 报告输出路径 ───────────────────────────────────────────────────
REPORT_OUTPUT_PATH = os.getenv("REPORT_OUTPUT_PATH", "./data/reports")
AUDIT_RECORDS_PATH = os.getenv("AUDIT_RECORDS_PATH", "./data/audit_records")
