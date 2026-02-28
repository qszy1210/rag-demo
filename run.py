import sys
import os

sys.path.insert(0, os.path.dirname(__file__))


def main():
    if len(sys.argv) < 2:
        print("RAG Demo — StarFlow API 助手")
        print()
        print("用法:")
        print("  python run.py index  - 构建知识库索引（首次运行必须执行）")
        print("  python run.py app    - 启动 Gradio 演示应用")
        sys.exit(1)

    command = sys.argv[1]

    if command == "index":
        from src.indexer import build_index
        from src.config import KNOWLEDGE_BASE_DIR

        build_index(KNOWLEDGE_BASE_DIR)
    elif command == "app":
        from src.app import create_app

        app = create_app()
        app.launch(server_name="0.0.0.0")
    else:
        print(f"未知命令: {command}")
        print("可用命令: index, app")
        sys.exit(1)


if __name__ == "__main__":
    main()
