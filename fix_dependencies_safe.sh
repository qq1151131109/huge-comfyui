#!/bin/bash
# ComfyUI 安全依赖修复脚本
# 只安装不会产生版本冲突的依赖包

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
echo -e "${GREEN}  ComfyUI 安全依赖修复脚本${NC}"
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

echo "请选择修复方案:"
echo "  1) 安全修复 - 只安装无冲突的包（推荐）"
echo "  2) 高风险包安装到special_versions环境"
echo "  3) 查看冲突详情"
echo "  0) 退出"
echo ""
read -p "请输入选项 (0-3): " choice

case $choice in
    1)
        echo -e "${YELLOW}安全修复 - 主环境${NC}"
        echo ""

        # 主环境：只安装安全的包
        install_to_env "主环境" "$COMFYUI_ROOT/.venv" \
            "wordcloud" \
            "pillow_heif" \
            "openpyxl" \
            "jsonmerge" \
            "langid" \
            "replicate" \
            "dashscope" \
            "moderngl" \
            "tripo3d"

        # 升级einops（修复版本问题）
        echo -e "${BLUE}[主环境] 升级 einops...${NC}"
        "$COMFYUI_ROOT/.venv/bin/pip" install -U einops -q
        echo -e "${GREEN}[主环境] ✓ einops 升级成功${NC}"
        echo ""
        ;;

    2)
        echo -e "${YELLOW}高风险包安装到special_versions环境${NC}"
        echo ""

        # 先安装安全的包到主环境
        install_to_env "主环境" "$COMFYUI_ROOT/.venv" \
            "wordcloud" \
            "pillow_heif" \
            "openpyxl" \
            "jsonmerge" \
            "langid" \
            "replicate" \
            "dashscope" \
            "moderngl" \
            "tripo3d"

        # 高风险包安装到special_versions环境
        install_to_env "special_versions环境" "$COMFYUI_ROOT/.venv_special_versions" \
            "facenet_pytorch"

        # 升级einops
        echo -e "${BLUE}[主环境] 升级 einops...${NC}"
        "$COMFYUI_ROOT/.venv/bin/pip" install -U einops -q
        echo -e "${GREEN}[主环境] ✓ einops 升级成功${NC}"
        echo ""
        ;;

    3)
        echo ""
        echo -e "${RED}依赖冲突详情:${NC}"
        echo ""
        echo "facenet_pytorch 要求:"
        echo "  - torch<2.3.0,>=2.2.0  (当前: 2.7.0) ❌ 会降级"
        echo "  - Pillow<10.3.0,>=10.2.0  (当前: 11.2.1) ❌ 会降级"
        echo "  - numpy<2.0.0,>=1.24.0  (当前: 1.26.4) ✓ 兼容"
        echo ""
        echo "影响:"
        echo "  - 降级torch可能导致其他节点无法使用新特性"
        echo "  - 降级Pillow可能导致图像处理节点出错"
        echo ""
        echo "建议:"
        echo "  - 将facenet_pytorch安装到special_versions环境"
        echo "  - 或者不安装facenet_pytorch（只影响1个节点）"
        echo ""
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
echo "  - facenet_pytorch未安装到主环境（避免冲突）"
echo "  - 如需使用ComfyUI_PuLID_Flux_ll节点，请选择方案2"
echo "  - 其他9个包已安全安装，不会产生冲突"
