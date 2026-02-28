from src.llm_client import LLMClient
from src.retriever import Retriever

SYSTEM_PROMPT_NO_RAG = (
    "你是一个 API 技术支持助手。请根据你的知识回答用户关于 StarFlow API 的问题。\n"
    "如果你不确定，请如实说明。"
)

SYSTEM_PROMPT_RAG = (
    "你是一个 API 技术支持助手。请**严格根据**以下参考文档来回答用户的问题。\n"
    "如果参考文档中没有相关信息，请明确说明'文档中未找到相关信息'。\n"
    "不要编造文档中不存在的内容。\n\n"
    "## 参考文档\n\n{context}"
)


class RAGChain:
    def __init__(self):
        self.retriever = Retriever()
        self.llm = LLMClient()

    def ask_without_rag(self, question: str) -> str:
        """无 RAG 路径：直接将问题发给大模型，不提供任何上下文。"""
        messages = [
            {"role": "system", "content": SYSTEM_PROMPT_NO_RAG},
            {"role": "user", "content": question},
        ]
        return self.llm.chat(messages)

    def ask_with_rag(self, question: str) -> tuple[str, list[dict]]:
        """有 RAG 路径：先检索相关文档，再将文档作为上下文发给大模型。"""
        # Step 1: 将用户问题向量化，检索最相关的文档片段
        retrieved = self.retriever.retrieve(question)

        # Step 2: 将检索到的片段拼接为上下文
        context_parts = []
        for i, chunk in enumerate(retrieved, 1):
            context_parts.append(
                f"### 片段 {i}（来源: {chunk['source']}）\n{chunk['text']}"
            )
        context = "\n\n".join(context_parts)

        # Step 3: 构造包含上下文的 prompt
        messages = [
            {
                "role": "system",
                "content": SYSTEM_PROMPT_RAG.format(context=context),
            },
            {"role": "user", "content": question},
        ]

        # Step 4: 调用大模型生成回答
        answer = self.llm.chat(messages)

        return answer, retrieved
