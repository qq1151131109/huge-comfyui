#!/bin/bash
# 修复剩余的依赖问题

set -e

COMFYUI_ROOT="/root/aigc_apps/huge-comfyui"
cd "$COMFYUI_ROOT"

# 颜色输出
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}  修复剩余依赖问题${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""

# 安装函数
install_to_env() {
    local env_name=$1
    local env_path=$2
    shift 2
    local packages=("$@")

    echo -e "${BLUE}[${env_name}] 安装依赖...${NC}"
    for pkg in "${packages[@]}"; do
        echo -e "  - ${pkg}"
    done

    "$env_path/bin/pip" install "${packages[@]}" -q

    if [ $? -eq 0 ]; then
        echo -e "${GREEN}[${env_name}] ✓ 安装成功${NC}"
    else
        echo -e "${RED}[${env_name}] ✗ 安装失败${NC}"
    fi
    echo ""
}

echo "选择修复方案:"
echo "  1) 安装常用依赖到主环境（推荐）"
echo "  2) 修复Git权限问题"
echo "  3) 修复BizyAir目录问题"
echo "  4) 重启special_versions服务"
echo "  5) 全部修复"
echo "  0) 退出"
echo ""
read -p "请输入选项 (0-5): " choice

case $choice in
    1)
        echo -e "${YELLOW}安装常用依赖到主环境...${NC}"
        echo ""

        # 主环境：安装新发现的依赖
        install_to_env "主环境" "$COMFYUI_ROOT/.venv" \
            "qwen-vl-utils" \
            "aiohttp-cors" \
            "groq" \
            "pillow-avif-plugin"

        # moviepy安装到主环境（注意版本）
        echo -e "${BLUE}[主环境] 安装 moviepy...${NC}"
        "$COMFYUI_ROOT/.venv/bin/pip" install "moviepy>=1.0.3" -q
        echo -e "${GREEN}[主环境] ✓ moviepy 安装成功${NC}"
        echo ""
        ;;

    2)
        echo -e "${YELLOW}修复Git权限问题...${NC}"
        echo ""
        git config --global --add safe.directory "$COMFYUI_ROOT/custom_nodes/ComfyUI-Allor"
        echo -e "${GREEN}✓ Git权限问题已修复${NC}"
        ;;

    3)
        echo -e "${YELLOW}修复BizyAir目录问题...${NC}"
        echo ""

        # 检查BizyAir目录
        if [ -d "$COMFYUI_ROOT/custom_nodes/BizyAir" ]; then
            # 创建js目录
            mkdir -p "$COMFYUI_ROOT/custom_nodes/BizyAir/js"
            echo -e "${GREEN}✓ 已创建 BizyAir/js 目录${NC}"
        else
            echo -e "${YELLOW}BizyAir目录不存在，可能已被禁用${NC}"
        fi
        ;;

    4)
        echo -e "${YELLOW}重启special_versions服务...${NC}"
        echo ""

        # 停止旧进程
        pkill -f "SERVICE_PORT=9016" || true
        sleep 2

        # 启动服务
        SERVICE_ENVIRONMENT="special_versions" \
        SERVICE_PORT="9016" \
        CUDA_VISIBLE_DEVICES="0" \
        nohup "$COMFYUI_ROOT/.venv_special_versions/bin/python" \
            "$COMFYUI_ROOT/services/node_service.py" \
            > /tmp/comfyui_services/special_versions.log 2>&1 &

        echo -e "${GREEN}✓ special_versions服务已重启${NC}"
        echo -e "${BLUE}PID: $!${NC}"

        # 等待启动
        sleep 10

        # 检查状态
        if curl --noproxy localhost -s "http://localhost:9016/health" > /dev/null 2>&1; then
            echo -e "${GREEN}✓ special_versions服务运行正常${NC}"
        else
            echo -e "${RED}✗ special_versions服务启动失败${NC}"
            echo -e "${YELLOW}查看日志: tail -f /tmp/comfyui_services/special_versions.log${NC}"
        fi
        ;;

    5)
        echo -e "${YELLOW}执行全部修复...${NC}"
        echo ""

        # 1. 安装依赖
        install_to_env "主环境" "$COMFYUI_ROOT/.venv" \
            "qwen-vl-utils" \
            "aiohttp-cors" \
            "groq" \
            "pillow-avif-plugin" \
            "moviepy>=1.0.3"

        # 2. 修复Git权限
        git config --global --add safe.directory "$COMFYUI_ROOT/custom_nodes/ComfyUI-Allor"
        echo -e "${GREEN}✓ Git权限已修复${NC}"
        echo ""

        # 3. 修复BizyAir
        if [ -d "$COMFYUI_ROOT/custom_nodes/BizyAir" ]; then
            mkdir -p "$COMFYUI_ROOT/custom_nodes/BizyAir/js"
            echo -e "${GREEN}✓ BizyAir目录已修复${NC}"
        fi
        echo ""

        # 4. 重启special_versions
        pkill -f "SERVICE_PORT=9016" || true
        sleep 2

        SERVICE_ENVIRONMENT="special_versions" \
        SERVICE_PORT="9016" \
        CUDA_VISIBLE_DEVICES="0" \
        nohup "$COMFYUI_ROOT/.venv_special_versions/bin/python" \
            "$COMFYUI_ROOT/services/node_service.py" \
            > /tmp/comfyui_services/special_versions.log 2>&1 &

        echo -e "${GREEN}✓ special_versions服务已重启${NC}"
        ;;

    0)
        echo "退出"
        exit 0
        ;;

    *)
        echo -e "${RED}无效选项${NC}"
        exit 1
        ;;
esac

echo ""
echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}  修复完成!${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""
echo "下一步："
echo "  1. 重启ComfyUI主服务"
echo "  2. 查看日志确认: tail -f /tmp/comfyui_services/main.log"
echo ""
echo "注意："
echo "  - 某些节点需要编译依赖（如diff_gaussian_rasterization）"
echo "  - 某些节点需要系统库（如libcudnn.so.8）"
echo "  - 某些节点与ComfyUI版本不兼容（如teacache）"
echo "  - 这些问题需要单独处理或禁用相关节点"
