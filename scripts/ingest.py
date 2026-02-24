"""
文档入库脚本 — 加载财务文档并构建向量索引
"""
import sys
from pathlib import Path

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT))

from src.config import FINANCE_DATA_PATH, MILVUS_URI
from src.rag.loader import load_documents
from src.rag.indexer import build_index


def main():
    print("=" * 60)
    print("💊 药企财务智能检查系统 - 文档入库")
    print("=" * 60)

    # 检查文档目录
    finance_path = Path(FINANCE_DATA_PATH)
    if not finance_path.exists():
        print(f"\n❌ 财务文档目录不存在: {FINANCE_DATA_PATH}")
        print("请创建目录并添加财务文档后重试")
        return

    # 统计文档数量
    doc_files = list(finance_path.glob("*.txt")) + \
                list(finance_path.glob("*.pdf")) + \
                list(finance_path.glob("*.docx")) + \
                list(finance_path.glob("*.xlsx"))
    
    if not doc_files:
        print(f"\n⚠️ 财务文档目录为空: {FINANCE_DATA_PATH}")
        print("请添加财务文档后重试")
        return

    print(f"\n📂 文档目录: {FINANCE_DATA_PATH}")
    print(f"📄 发现 {len(doc_files)} 个文档文件")

    # 加载文档
    print("\n⏳ 正在加载文档...")
    documents = load_documents(FINANCE_DATA_PATH)

    if not documents:
        print("\n❌ 未成功加载任何文档")
        return

    # 构建索引
    print("\n⏳ 正在构建向量索引...")
    build_index(documents, reset=True)

    print("\n" + "=" * 60)
    print("✅ 文档入库完成！")
    print(f"   向量库文件: {MILVUS_URI}")
    print("   现在可以启动应用进行财务检查")
    print("=" * 60)


if __name__ == "__main__":
    main()
