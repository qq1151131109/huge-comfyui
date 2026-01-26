#!/bin/bash
# ComfyUI 微服务架构依赖修复脚本
# 根据节点的依赖冲突情况，将依赖安装到合适的环境中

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
echo -e "${GREEN}  ComfyUI 依赖修复脚本${NC}"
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

echo "请选择要修复的环境:"
echo "  1) 主环境 (.venv) - 安装通用依赖"
echo "  2) 所有环境 - 完整修复"
echo "  3) 仅修复Git权限问题"
echo "  4) 自定义选择"
echo "  0) 退出"
echo ""
read -p "请输入选项 (0-4): " choice

case $choice in
    1)
        echo -e "${YELLOW}修复主环境依赖...${NC}"
        echo ""

        # 主环境：安装最常用的依赖
        install_to_env "主环境" "$COMFYUI_ROOT/.venv" \
            "wordcloud" \
            "pillow_heif" \
            "openpyxl" \
            "facenet_pytorch" \
            "jsonmerge" \
            "langid" \
            "replicate" \
            "dashscope" \
            "moderngl" \
            "tripo3d"
        ;;

    2)
        echo -e "${YELLOW}修复所有环境依赖...${NC}"
        echo ""

        # 主环境：通用依赖
        install_to_env "主环境" "$COMFYUI_ROOT/.venv" \
            "wordcloud" \
            "pillow_heif" \
            "openpyxl" \
            "facenet_pytorch" \
            "jsonmerge" \
            "langid" \
            "replicate" \
            "dashscope" \
            "moderngl" \
            "tripo3d"

        # numpy2环境：可能需要的依赖
        install_to_env "numpy2环境" "$COMFYUI_ROOT/.venv_numpy2" \
            "wordcloud" \
            "pillow_heif"

        # transformers_old环境：旧版本兼容依赖
        install_to_env "transformers_old环境" "$COMFYUI_ROOT/.venv_transformers_old" \
            "jsonmerge" \
            "langid"

        # moviepy1环境：moviepy相关
        # moviepy 1.0.3已经安装，不需要额外依赖

        # special_versions环境：特殊依赖
        install_to_env "special_versions环境" "$COMFYUI_ROOT/.venv_special_versions" \
            "facenet_pytorch" \
            "moderngl"
        ;;

    3)
        echo -e "${YELLOW}修复Git权限问题...${NC}"
        echo ""
        git config --global --add safe.directory "$COMFYUI_ROOT/custom_nodes/ComfyUI-Allor"
        echo -e "${GREEN}✓ Git权限问题已修复${NC}"
        ;;

    4)
        echo ""
        echo "可选依赖包："
        echo "  1) wordcloud - 词云生成"
        echo "  2) pillow_heif - HEIF图像支持"
        echo "  3) openpyxl - Excel文件处理"
        echo "  4) facenet_pytorch - 人脸识别"
        echo "  5) jsonmerge - JSON合并"
        echo "  6) langid - 语言识别"
        echo "  7) replicate - Replicate API"
        echo "  8) dashscope - 阿里云API"
        echo "  9) moderngl - OpenGL渲染"
        echo " 10) tripo3d - 3D模型生成"
        echo " 11) moviepy - 视频处理（注意版本冲突）"
        echo ""
        read -p "请输入要安装的包编号（用空格分隔，如: 1 2 3）: " selections

        packages=()
        for num in $selections; do
            case $num in
                1) packages+=("wordcloud") ;;
                2) packages+=("pillow_heif") ;;
                3) packages+=("openpyxl") ;;
                4) packages+=("facenet_pytorch") ;;
                5) packages+=("jsonmerge") ;;
                6) packages+=("langid") ;;
                7) packages+=("replicate") ;;
                8) packages+=("dashscope") ;;
                9) packages+=("moderngl") ;;
                10) packages+=("tripo3d") ;;
                11) packages+=("moviepy") ;;
            esac
        done

        if [ ${#packages[@]} -gt 0 ]; then
            install_to_env "主环境" "$COMFYUI_ROOT/.venv" "${packages[@]}"
        else
            echo -e "${YELLOW}未选择任何包${NC}"
        fi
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
echo "  1. 重启ComfyUI服务: ./scripts/stop_services.sh && ./scripts/start_services.sh"
echo "  2. 查看日志确认节点加载: tail -f /tmp/comfyui_services/main.log"
echo ""
echo "注意事项："
echo "  - 某些依赖可能需要额外的系统库"
echo "  - 如果安装失败，请检查网络连接或使用代理"
echo "  - 部分节点可能需要下载模型文件"
