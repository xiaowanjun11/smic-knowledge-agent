"""
FAISS 索引构建脚本：一次性将所有 PDF 向量化并保存
运行方式：python build_index.py

注意：需要有效的 OPENAI_API_KEY，索引构建需要调用 OpenAI Embedding API
构建一次后，后续启动应用会直接加载已有索引，不再重复调用 API
"""
from src.document_loader import load_pdfs, split_documents, build_vectorstore

if __name__ == "__main__":
    print("=" * 50)
    print("开始构建 FAISS 向量索引")
    print("=" * 50)
    docs = load_pdfs()
    chunks = split_documents(docs)
    vectorstore = build_vectorstore(chunks)
    print("\n索引构建完成！")
    print(f"共索引 {vectorstore.index.ntotal} 个向量")
