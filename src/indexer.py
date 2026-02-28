import glob
import os

import chromadb
from langchain_text_splitters import RecursiveCharacterTextSplitter

from src.config import CHROMA_PERSIST_DIR, CHUNK_OVERLAP, CHUNK_SIZE


def load_documents(docs_dir: str) -> list[dict]:
    """从知识库目录加载所有 Markdown 文件。"""
    documents = []
    for filepath in sorted(glob.glob(os.path.join(docs_dir, "*.md"))):
        with open(filepath, "r", encoding="utf-8") as f:
            content = f.read()
        documents.append(
            {"content": content, "source": os.path.basename(filepath)}
        )
    return documents


def split_documents(documents: list[dict]) -> list[dict]:
    """将文档分割成小块，用于向量化存储。"""
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        separators=["\n## ", "\n### ", "\n\n", "\n", " "],
    )
    chunks = []
    for doc in documents:
        splits = splitter.split_text(doc["content"])
        for i, text in enumerate(splits):
            chunks.append(
                {
                    "text": text,
                    "source": doc["source"],
                    "chunk_id": f"{doc['source']}_chunk_{i}",
                }
            )
    return chunks


def build_index(docs_dir: str):
    """完整的索引构建流程：加载 → 分块 → 存储到 ChromaDB（自动向量化）。"""
    print(f"[1/3] 加载文档: {docs_dir}")
    documents = load_documents(docs_dir)
    print(f"      已加载 {len(documents)} 个文档")

    print("[2/3] 分割文档为小块...")
    chunks = split_documents(documents)
    print(f"      已生成 {len(chunks)} 个文本块")

    print("[3/3] 写入 ChromaDB（内置 Embedding 自动向量化）...")
    client = chromadb.PersistentClient(path=CHROMA_PERSIST_DIR)

    try:
        client.delete_collection("starflow_docs")
    except Exception:
        pass

    collection = client.create_collection(
        name="starflow_docs", metadata={"hnsw:space": "cosine"}
    )

    texts = [c["text"] for c in chunks]
    ids = [c["chunk_id"] for c in chunks]
    metadatas = [{"source": c["source"]} for c in chunks]

    collection.add(
        documents=texts,
        ids=ids,
        metadatas=metadatas,
    )

    print(f"\n索引构建完成！共 {len(chunks)} 个文本块已存入 {CHROMA_PERSIST_DIR}")


if __name__ == "__main__":
    from src.config import KNOWLEDGE_BASE_DIR

    build_index(KNOWLEDGE_BASE_DIR)
