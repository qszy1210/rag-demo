import chromadb

from src.config import CHROMA_PERSIST_DIR, TOP_K


class Retriever:
    def __init__(self):
        self.client = chromadb.PersistentClient(path=CHROMA_PERSIST_DIR)
        self.collection = self.client.get_collection("starflow_docs")

    def retrieve(self, query: str, top_k: int | None = None) -> list[dict]:
        """将用户问题向量化，从 ChromaDB 中检索最相关的文档片段。"""
        k = top_k or TOP_K

        results = self.collection.query(
            query_texts=[query],
            n_results=k,
        )

        retrieved = []
        for i in range(len(results["documents"][0])):
            retrieved.append(
                {
                    "text": results["documents"][0][i],
                    "source": results["metadatas"][0][i]["source"],
                    "distance": results["distances"][0][i],
                }
            )
        return retrieved
