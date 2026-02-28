import gradio as gr

from src.rag_chain import RAGChain

DEMO_QUESTIONS = [
    "StarFlow API 如何进行身份认证？",
    "如何对列表接口的结果进行分页？",
    "请求被限流后会返回什么错误？",
    "如何创建一个新的工作流？",
    "StarFlow 的错误码体系是怎样的？",
]

chain = None


def get_chain():
    global chain
    if chain is None:
        chain = RAGChain()
    return chain


def process_question(question: str):
    if not question.strip():
        return "请输入问题", "请输入问题", ""

    try:
        c = get_chain()
    except Exception as e:
        error_msg = f"初始化失败: {e}\n\n请确保已运行 `python run.py index` 构建索引。"
        return error_msg, error_msg, ""

    no_rag_answer = c.ask_without_rag(question)
    rag_answer, sources = c.ask_with_rag(question)

    source_text = ""
    for i, s in enumerate(sources, 1):
        similarity = max(0, 1 - s["distance"])
        source_text += (
            f"**片段 {i}** — 来源: `{s['source']}` | "
            f"相似度: {similarity:.2%}\n\n"
        )
        source_text += f"> {s['text']}\n\n---\n\n"

    return no_rag_answer, rag_answer, source_text


def create_app():
    with gr.Blocks(title="RAG Demo — StarFlow API") as app:
        gr.Markdown(
            "# RAG 效果演示 — StarFlow API 助手\n\n"
            "对比 **无 RAG**（大模型直接回答）和 **有 RAG**（检索增强生成）的效果差异。\n\n"
            "StarFlow 是一个**虚构的 API 产品**，大模型训练数据中不存在相关信息，"
            "因此无 RAG 时大模型会产生 **幻觉**（Hallucination）—— 自信地给出错误答案。"
        )

        with gr.Row():
            question_input = gr.Textbox(
                label="输入你关于 StarFlow API 的问题",
                placeholder="例如：StarFlow API 如何进行身份认证？",
                lines=2,
                scale=4,
            )
            submit_btn = gr.Button(
                "提问", variant="primary", scale=1, min_width=100
            )

        gr.Examples(
            examples=DEMO_QUESTIONS,
            inputs=question_input,
            label="预设演示问题（点击自动填入）",
        )

        with gr.Row(equal_height=True):
            with gr.Column():
                gr.Markdown("### ❌ 无 RAG — 大模型直接回答")
                no_rag_output = gr.Markdown()
            with gr.Column():
                gr.Markdown("### ✅ 有 RAG — 检索增强回答")
                rag_output = gr.Markdown()

        with gr.Accordion("📄 检索到的文档片段（来源溯源）", open=False):
            source_output = gr.Markdown()

        submit_btn.click(
            fn=process_question,
            inputs=[question_input],
            outputs=[no_rag_output, rag_output, source_output],
        )
        question_input.submit(
            fn=process_question,
            inputs=[question_input],
            outputs=[no_rag_output, rag_output, source_output],
        )

    return app


if __name__ == "__main__":
    app = create_app()
    app.launch(server_name="0.0.0.0")
