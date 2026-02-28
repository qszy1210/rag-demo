#!/usr/bin/env bash
set -e

PROJECT_DIR="$(cd "$(dirname "$0")" && pwd)"
VENV_DIR="$PROJECT_DIR/.venv"
ENV_FILE="$PROJECT_DIR/.env"
CHROMA_DIR="$PROJECT_DIR/chroma_db"

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
CYAN='\033[0;36m'
NC='\033[0m'

print_step() { echo -e "${CYAN}[步骤]${NC} $1"; }
print_ok()   { echo -e "${GREEN}[完成]${NC} $1"; }
print_warn() { echo -e "${YELLOW}[提示]${NC} $1"; }
print_err()  { echo -e "${RED}[错误]${NC} $1"; }

show_usage() {
    echo ""
    echo "RAG Demo — StarFlow API 助手"
    echo ""
    echo "用法: ./start.sh <命令>"
    echo ""
    echo "命令:"
    echo "  setup    首次运行：创建虚拟环境 + 安装依赖 + 构建索引"
    echo "  app      启动 Gradio 演示应用"
    echo "  index    重新构建知识库索引"
    echo "  clean    清理虚拟环境和索引数据"
    echo ""
    echo "首次使用请执行:"
    echo "  1. cp .env.example .env    # 编辑 .env 填入 DEEPSEEK_API_KEY"
    echo "  2. ./start.sh setup        # 初始化环境并构建索引"
    echo "  3. ./start.sh app          # 启动演示"
    echo ""
}

DEPS_MARKER="$VENV_DIR/.deps_installed"

ensure_venv() {
    if [ ! -d "$VENV_DIR" ]; then
        print_step "创建 Python 虚拟环境: $VENV_DIR"
        python3 -m venv "$VENV_DIR"
        print_ok "虚拟环境已创建"
    fi
    source "$VENV_DIR/bin/activate"
    print_ok "已激活虚拟环境: $(python3 --version)"

    if [ ! -f "$DEPS_MARKER" ]; then
        install_deps
    fi
}

install_deps() {
    print_step "安装 Python 依赖（首次安装需下载较大的模型库，请耐心等待）..."
    pip install --upgrade pip
    pip install -r "$PROJECT_DIR/requirements.txt"
    touch "$DEPS_MARKER"
    print_ok "依赖安装完成"
}

ensure_embedding_model() {
    ONNX_CACHE="$HOME/.cache/chroma/onnx_models/all-MiniLM-L6-v2"
    ONNX_TAR="$ONNX_CACHE/onnx.tar.gz"
    ONNX_DIR="$ONNX_CACHE/onnx"
    ONNX_URL="https://chroma-onnx-models.s3.amazonaws.com/all-MiniLM-L6-v2/onnx.tar.gz"

    if [ -d "$ONNX_DIR" ] && [ "$(ls -A "$ONNX_DIR" 2>/dev/null)" ]; then
        print_ok "Embedding 模型已缓存"
        return
    fi

    mkdir -p "$ONNX_CACHE"
    print_step "下载 Embedding 模型（约 80MB，支持断点续传 + 自动重试）..."
    curl -C - -L --retry 5 --retry-delay 3 --retry-all-errors \
         --connect-timeout 30 --progress-bar -o "$ONNX_TAR" "$ONNX_URL"

    print_step "解压模型文件..."
    tar -xzf "$ONNX_TAR" -C "$ONNX_CACHE"
    print_ok "Embedding 模型已就绪"
}

check_env() {
    if [ ! -f "$ENV_FILE" ]; then
        print_warn ".env 文件不存在，正在从模板创建..."
        cp "$PROJECT_DIR/.env.example" "$ENV_FILE"
        print_err "请编辑 $ENV_FILE 填入你的 DEEPSEEK_API_KEY，然后重新运行"
        exit 1
    fi
    if grep -q "your_api_key_here" "$ENV_FILE"; then
        print_err "请先编辑 $ENV_FILE 将 DEEPSEEK_API_KEY 替换为你的真实 API Key"
        exit 1
    fi
}

cmd_setup() {
    echo ""
    echo "========================================="
    echo "  RAG Demo 初始化设置"
    echo "========================================="
    echo ""

    ensure_venv
    check_env
    ensure_embedding_model

    print_step "构建知识库索引..."
    python3 "$PROJECT_DIR/run.py" index

    echo ""
    print_ok "初始化完成！运行 ./start.sh app 启动演示"
    echo ""
}

cmd_app() {
    ensure_venv
    check_env

    if [ ! -d "$CHROMA_DIR" ]; then
        print_warn "未检测到索引数据，先构建索引..."
        python3 "$PROJECT_DIR/run.py" index
    fi

    print_step "启动 Gradio 演示应用..."
    echo ""
    python3 "$PROJECT_DIR/run.py" app
}

cmd_index() {
    ensure_venv
    check_env

    print_step "重新构建知识库索引..."
    python3 "$PROJECT_DIR/run.py" index
}

cmd_clean() {
    echo ""
    print_warn "即将清理以下内容:"
    [ -d "$VENV_DIR" ]  && echo "  - 虚拟环境: $VENV_DIR"
    [ -d "$CHROMA_DIR" ] && echo "  - 索引数据: $CHROMA_DIR"
    echo ""
    read -p "确认清理？(y/N) " confirm
    if [ "$confirm" = "y" ] || [ "$confirm" = "Y" ]; then
        [ -d "$VENV_DIR" ]  && rm -rf "$VENV_DIR"  && print_ok "虚拟环境已清理"
        [ -d "$CHROMA_DIR" ] && rm -rf "$CHROMA_DIR" && print_ok "索引数据已清理"
    else
        echo "已取消"
    fi
}

case "${1:-}" in
    setup) cmd_setup ;;
    app)   cmd_app   ;;
    index) cmd_index ;;
    clean) cmd_clean ;;
    *)     show_usage ;;
esac
