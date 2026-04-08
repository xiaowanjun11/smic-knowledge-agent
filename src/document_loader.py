"""
文档加载与向量化模块
核心技术栈：PyPDF + LangChain TextSplitter + OpenAI Embedding + FAISS
"""
import os
from pathlib import Path
from typing import List

from langchain_community.document_loaders import PyPDFLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_openai import OpenAIEmbeddings
from langchain_community.vectorstores import FAISS
from langchain.schema import Document

from src.config import (
    PDF_DIR, VECTORSTORE_DIR, EMBED_MODEL,
    CHUNK_SIZE, CHUNK_OVERLAP, API_KEY, BASE_URL
)


def load_pdfs(pdf_dir: Path = PDF_DIR) -> List[Document]:
    """
    遍历目录，加载所有 PDF 文件。
    每个 Document 对象包含 page_content（文本）和 metadata（来源文件、页码）。
    """
    documents = []
    pdf_files = list(pdf_dir.glob("*.pdf"))

    if not pdf_files:
        raise FileNotFoundError(f"在 {pdf_dir} 目录下未找到 PDF 文件")

    print(f"发现 {len(pdf_files)} 个 PDF 文件，开始加载...")

    for pdf_path in pdf_files:
        try:
            loader = PyPDFLoader(str(pdf_path))
            pages = loader.load()
            # 在 metadata 中记录来源文件名，方便溯源
            for page in pages:
                page.metadata["source_file"] = pdf_path.name
            documents.extend(pages)
            print(f"  ✓ {pdf_path.name} ({len(pages)} 页)")
        except Exception as e:
            print(f"  ✗ 加载 {pdf_path.name} 失败: {e}")

    print(f"共加载 {len(documents)} 页文档")
    return documents


def split_documents(documents: List[Document]) -> List[Document]:
    """
    将长文档切分为适合向量检索的小块。

    RecursiveCharacterTextSplitter 策略：
    优先按段落(\n\n)切分 → 按换行(\n)切分 → 按句子(.?!)切分 → 按字符切分
    保证每块在语义上尽量完整。
    """
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        separators=["\n\n", "\n", "。", "！", "？", "；", " ", ""],
    )
    chunks = splitter.split_documents(documents)
    print(f"文档切分完成：{len(documents)} 页 → {len(chunks)} 个文本块")
    return chunks


def build_vectorstore(chunks: List[Document], save_dir: Path = VECTORSTORE_DIR) -> FAISS:
    """
    将文本块向量化并存入 FAISS 索引。

    流程：chunk → OpenAI text-embedding-3-small → 768维向量 → FAISS 内积索引
    索引持久化到磁盘，避免每次启动重新构建。
    """
    print(f"使用模型 {EMBED_MODEL} 生成向量...")
    embed_kwargs = {
        "model": EMBED_MODEL,
        "openai_api_key": API_KEY,
        "chunk_size": 25,                   # 百炼 API 每批最多 25 条
        "check_embedding_ctx_length": False, # 关闭 tiktoken 分词预处理，百炼不接受 token ID 格式
    }
    if BASE_URL:
        embed_kwargs["openai_api_base"] = BASE_URL
    embeddings = OpenAIEmbeddings(**embed_kwargs)

    vectorstore = FAISS.from_documents(chunks, embeddings)

    # 保存到磁盘
    save_dir.mkdir(parents=True, exist_ok=True)
    vectorstore.save_local(str(save_dir))
    print(f"FAISS 索引已保存至 {save_dir}")

    return vectorstore


def load_vectorstore(save_dir: Path = VECTORSTORE_DIR) -> FAISS:
    """
    从磁盘加载已有的 FAISS 索引，避免重复构建。
    """
    embed_kwargs = {
        "model": EMBED_MODEL,
        "openai_api_key": API_KEY,
        "chunk_size": 25,
        "check_embedding_ctx_length": False,
    }
    if BASE_URL:
        embed_kwargs["openai_api_base"] = BASE_URL
    embeddings = OpenAIEmbeddings(**embed_kwargs)
    vectorstore = FAISS.load_local(
        str(save_dir),
        embeddings,
        allow_dangerous_deserialization=True  # 加载本地可信文件需要此参数
    )
    return vectorstore


def get_or_build_vectorstore() -> FAISS:
    """
    智能加载：存在索引则直接加载，否则从 PDF 重新构建。
    这是应用启动时调用的入口函数。
    """
    index_file = VECTORSTORE_DIR / "index.faiss"

    if index_file.exists():
        print("检测到已有 FAISS 索引，直接加载...")
        return load_vectorstore()
    else:
        print("未检测到 FAISS 索引，开始从 PDF 构建...")
        docs = load_pdfs()
        chunks = split_documents(docs)
        return build_vectorstore(chunks)
