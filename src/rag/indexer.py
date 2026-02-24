"""
向量索引器 — 使用 Milvus Lite（本地文件模式）作为向量数据库
Embedding：本地 sentence-transformers 多语言模型
"""
import os
from typing import List, Optional

from langchain_milvus import Milvus
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_core.documents import Document

from src.config import MILVUS_URI, COLLECTION_NAME, EMBEDDING_MODEL

# 模块级缓存：避免重复加载 Embedding 模型（~400MB）
_embedding_model: Optional[HuggingFaceEmbeddings] = None


def get_embedding_model() -> HuggingFaceEmbeddings:
    """初始化本地 Embedding 模型（首次运行自动下载），使用缓存避免重复加载"""
    global _embedding_model
    if _embedding_model is None:
        _embedding_model = HuggingFaceEmbeddings(
            model_name=EMBEDDING_MODEL,
            model_kwargs={"device": "cpu"},
            encode_kwargs={"normalize_embeddings": True},
        )
    return _embedding_model


def build_index(documents: List[Document], reset: bool = False) -> Milvus:
    """构建或更新 Milvus 向量索引"""
    if reset and os.path.exists(MILVUS_URI):
        os.remove(MILVUS_URI)
        print(f"已清空旧索引 {MILVUS_URI}，重新构建...")

    embeddings = get_embedding_model()

    print(f"  向量库: Milvus Lite  →  {MILVUS_URI}")
    print(f"  集合名: {COLLECTION_NAME}")
    print(f"  文档数: {len(documents)}")

    vectorstore = Milvus.from_documents(
        documents=documents,
        embedding=embeddings,
        collection_name=COLLECTION_NAME,
        connection_args={"uri": MILVUS_URI},
        drop_old=reset,
    )

    print(f"\n✅ Milvus 索引构建完成，共 {len(documents)} 个向量")
    return vectorstore


def load_index() -> Milvus:
    """加载已有 Milvus 索引"""
    embeddings = get_embedding_model()
    return Milvus(
        embedding_function=embeddings,
        collection_name=COLLECTION_NAME,
        connection_args={"uri": MILVUS_URI},
    )
