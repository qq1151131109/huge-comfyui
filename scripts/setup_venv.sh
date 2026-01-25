#!/bin/bash
# ComfyUI 5环境虚拟环境设置脚本
# 基于现有环境复制，减少下载时间

set -e

COMFYUI_ROOT="/mnt/shenglin/huge_banana/ComfyUI"
ENV_DIR="$COMFYUI_ROOT/environments"
BASE_VENV="$COMFYUI_ROOT/.venv"  # 基础环境（已配置完整）

# 颜色输出
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}  ComfyUI 5环境虚拟环境设置${NC}"
echo -e "${GREEN}  (基于现有环境复制，减少下载)${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""

# 检查基础环境
if [ ! -d "$BASE_VENV" ]; then
    echo -e "${RED}错误: 基础环境不存在: $BASE_VENV${NC}"
    exit 1
fi

echo -e "${GREEN}基础环境: $BASE_VENV${NC}"
echo ""

# 复制并修改环境函数
clone_and_modify_venv() {
    local venv_name=$1
    local venv_path="$COMFYUI_ROOT/.venv_$venv_name"
    local modify_cmd=$2

    echo -e "${BLUE}========================================${NC}"
    echo -e "${BLUE}创建 $venv_name 环境${NC}"
    echo -e "${BLUE}========================================${NC}"

    if [ -d "$venv_path" ]; then
        echo -e "${YELLOW}环境已存在: $venv_path${NC}"
        read -p "是否重新创建? (y/N): " confirm
        if [ "$confirm" != "y" ] && [ "$confirm" != "Y" ]; then
            echo -e "${YELLOW}跳过 $venv_name${NC}"
            echo ""
            return 0
        fi
        echo -e "${YELLOW}删除旧环境...${NC}"
        rm -rf "$venv_path"
    fi

    echo -e "${GREEN}复制基础环境...${NC}"
    cp -r "$BASE_VENV" "$venv_path"

    # 修复 venv 路径
    echo -e "${GREEN}修复环境路径...${NC}"
    sed -i "s|$BASE_VENV|$venv_path|g" "$venv_path/bin/activate"
    sed -i "s|$BASE_VENV|$venv_path|g" "$venv_path/bin/pip"
    sed -i "s|$BASE_VENV|$venv_path|g" "$venv_path/bin/pip3"

    # 重新创建 python 符号链接
    rm -f "$venv_path/bin/python" "$venv_path/bin/python3"
    ln -s "$(which python3)" "$venv_path/bin/python3"
    ln -s "$venv_path/bin/python3" "$venv_path/bin/python"

    # 执行修改命令
    if [ -n "$modify_cmd" ]; then
        echo -e "${GREEN}修改依赖版本...${NC}"
        eval "$venv_path/bin/pip $modify_cmd"
    fi

    # 验证
    echo -e "${GREEN}验证安装...${NC}"
    "$venv_path/bin/python" -c "import numpy; print(f'  NumPy: {numpy.__version__}')" 2>/dev/null || echo "  NumPy: 未安装"
    "$venv_path/bin/python" -c "import torch; print(f'  PyTorch: {torch.__version__}')" 2>/dev/null || echo "  PyTorch: 未安装"

    echo -e "${GREEN}✓ $venv_name 环境创建完成${NC}"
    echo ""
}

# 显示菜单
echo "请选择要创建的环境:"
echo "  1) numpy1 - NumPy 1.x 环境 (降级 numpy)"
echo "  2) transformers_old - 旧版 transformers 环境"
echo "  3) moviepy1 - moviepy 1.x 环境"
echo "  4) special_versions - 特殊版本环境"
echo "  5) 全部创建"
echo "  0) 退出"
echo ""
read -p "请输入选项 (0-5): " choice

case $choice in
    1)
        clone_and_modify_venv "numpy1" "install 'numpy<2.0' --force-reinstall -q"
        ;;
    2)
        clone_and_modify_venv "transformers_old" "install transformers==4.40.1 diffusers==0.27.2 accelerate==0.23.0 matplotlib==3.7.5 modelscope==1.15.0 'huggingface-hub==0.25.2' 'numpy<2.0' --force-reinstall -q"
        ;;
    3)
        clone_and_modify_venv "moviepy1" "install moviepy==1.0.3 'numpy<2.0' --force-reinstall -q"
        ;;
    4)
        clone_and_modify_venv "special_versions" "install open_clip_torch==2.26.1 'openai>=1.12.0,<1.57.2' 'modelscope>=1.15.0,<1.21.0' 'matplotlib>=3.7.4,<3.9.1' 'huggingface-hub>=0.25.2,<0.34' 'numpy<2.0' --force-reinstall -q"
        ;;
    5)
        clone_and_modify_venv "numpy1" "install 'numpy<2.0' --force-reinstall -q"
        clone_and_modify_venv "transformers_old" "install transformers==4.40.1 diffusers==0.27.2 accelerate==0.23.0 matplotlib==3.7.5 modelscope==1.15.0 'huggingface-hub==0.25.2' 'numpy<2.0' --force-reinstall -q"
        clone_and_modify_venv "moviepy1" "install moviepy==1.0.3 'numpy<2.0' --force-reinstall -q"
        clone_and_modify_venv "special_versions" "install open_clip_torch==2.26.1 'openai>=1.12.0,<1.57.2' 'modelscope>=1.15.0,<1.21.0' 'matplotlib>=3.7.4,<3.9.1' 'huggingface-hub>=0.25.2,<0.34' 'numpy<2.0' --force-reinstall -q"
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

echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}  设置完成!${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""
echo "下一步:"
echo "  1. 启动服务: ./scripts/start_services.sh"
echo "  2. 查看状态: ./scripts/status.sh"
