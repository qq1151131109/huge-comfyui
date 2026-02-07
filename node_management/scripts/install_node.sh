#!/bin/bash
# install_node.sh - 安装 ComfyUI 自定义节点
# 用法: ./install_node.sh <仓库URL> <节点名称>
# 示例: ./install_node.sh https://github.com/ltdrdata/ComfyUI-Manager ComfyUI-Manager

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
COMFYUI_DIR="$SCRIPT_DIR/../.."
CUSTOM_NODES_DIR="$COMFYUI_DIR/custom_nodes"
SNAPSHOT_DIR="$SCRIPT_DIR/../env_snapshots"
LOG_DIR="$SCRIPT_DIR/../logs"

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

# 检查参数
if [ -z "$1" ] || [ -z "$2" ]; then
    echo -e "${RED}错误: 请提供仓库URL和节点名称${NC}"
    echo "用法: $0 <仓库URL> <节点名称>"
    echo "示例: $0 https://github.com/ltdrdata/ComfyUI-Manager ComfyUI-Manager"
    exit 1
fi

REPO_URL="$1"
NODE_NAME="$2"
NODE_DIR="$CUSTOM_NODES_DIR/$NODE_NAME"
TIMESTAMP=$(date +%Y%m%d_%H%M%S)

# 检查节点是否已存在
if [ -d "$NODE_DIR" ]; then
    echo -e "${YELLOW}警告: 节点目录已存在: $NODE_DIR${NC}"
    read -p "是否删除并重新安装? (y/N): " confirm
    if [[ "$confirm" != "y" && "$confirm" != "Y" ]]; then
        echo "已取消安装"
        exit 0
    fi
    rm -rf "$NODE_DIR"
fi

# 确保目录存在
mkdir -p "$CUSTOM_NODES_DIR"
mkdir -p "$SNAPSHOT_DIR"
mkdir -p "$LOG_DIR"

# 激活虚拟环境
if [ -f "$COMFYUI_DIR/venv/bin/activate" ]; then
    source "$COMFYUI_DIR/venv/bin/activate"
fi

echo -e "${BLUE}========================================${NC}"
echo -e "${BLUE}  安装节点: $NODE_NAME${NC}"
echo -e "${BLUE}========================================${NC}"
echo ""

# 第1步：创建安装前快照
echo -e "${YELLOW}[1/5] 创建安装前快照...${NC}"
BEFORE_SNAPSHOT="${TIMESTAMP}_before_install_${NODE_NAME}.txt"
pip freeze > "$SNAPSHOT_DIR/$BEFORE_SNAPSHOT"
echo -e "${GREEN}✓ 快照已保存: $BEFORE_SNAPSHOT${NC}"
echo ""

# 第2步：克隆仓库
echo -e "${YELLOW}[2/5] 克隆仓库...${NC}"
cd "$CUSTOM_NODES_DIR"
git clone "$REPO_URL" "$NODE_NAME" 2>&1 | tee "$LOG_DIR/${TIMESTAMP}_clone_${NODE_NAME}.log"
echo -e "${GREEN}✓ 仓库克隆完成${NC}"
echo ""

# 第3步：检查并安装依赖
echo -e "${YELLOW}[3/5] 检查依赖...${NC}"
cd "$NODE_DIR"

if [ -f "requirements.txt" ]; then
    echo "发现 requirements.txt，内容如下:"
    echo "----------------------------------------"
    cat requirements.txt
    echo "----------------------------------------"
    echo ""

    # 预览安装
    echo "预览依赖安装..."
    pip install -r requirements.txt --dry-run 2>&1 | head -50
    echo ""

    read -p "是否继续安装依赖? (Y/n): " confirm
    if [[ "$confirm" == "n" || "$confirm" == "N" ]]; then
        echo -e "${YELLOW}跳过依赖安装${NC}"
    else
        echo -e "${YELLOW}[4/5] 安装依赖...${NC}"
        pip install -r requirements.txt 2>&1 | tee "$LOG_DIR/${TIMESTAMP}_install_${NODE_NAME}.log"
        echo -e "${GREEN}✓ 依赖安装完成${NC}"
    fi
else
    echo "未发现 requirements.txt，跳过依赖安装"
fi
echo ""

# 第5步：创建安装后快照
echo -e "${YELLOW}[5/5] 创建安装后快照...${NC}"
AFTER_SNAPSHOT="${TIMESTAMP}_after_install_${NODE_NAME}.txt"
pip freeze > "$SNAPSHOT_DIR/$AFTER_SNAPSHOT"
echo -e "${GREEN}✓ 快照已保存: $AFTER_SNAPSHOT${NC}"
echo ""

# 显示安装摘要
echo -e "${BLUE}========================================${NC}"
echo -e "${BLUE}  安装完成${NC}"
echo -e "${BLUE}========================================${NC}"
echo ""
echo "节点名称: $NODE_NAME"
echo "安装路径: $NODE_DIR"
echo "安装前快照: $BEFORE_SNAPSHOT"
echo "安装后快照: $AFTER_SNAPSHOT"
echo ""

# 显示依赖变化
BEFORE_COUNT=$(wc -l < "$SNAPSHOT_DIR/$BEFORE_SNAPSHOT")
AFTER_COUNT=$(wc -l < "$SNAPSHOT_DIR/$AFTER_SNAPSHOT")
DIFF_COUNT=$((AFTER_COUNT - BEFORE_COUNT))

echo "依赖变化: $BEFORE_COUNT -> $AFTER_COUNT (${DIFF_COUNT:+"+"}$DIFF_COUNT)"
echo ""

# 验证环境
echo "验证环境..."
pip check && echo -e "${GREEN}✓ 环境检查通过${NC}" || echo -e "${YELLOW}⚠ 存在依赖问题，请检查${NC}"

echo ""
echo -e "${YELLOW}提示: 请启动 ComfyUI 测试节点是否正常工作${NC}"
echo -e "${YELLOW}提示: 测试成功后，请更新 NODES_REGISTRY.md${NC}"
