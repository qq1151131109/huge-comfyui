#!/bin/bash
# snapshot.sh - 创建环境快照
# 用法: ./snapshot.sh <描述>
# 示例: ./snapshot.sh "before_install_comfyui-manager"

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SNAPSHOT_DIR="$SCRIPT_DIR/../env_snapshots"
COMFYUI_DIR="$SCRIPT_DIR/../.."

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# 检查参数
if [ -z "$1" ]; then
    echo -e "${RED}错误: 请提供快照描述${NC}"
    echo "用法: $0 <描述>"
    echo "示例: $0 before_install_comfyui-manager"
    exit 1
fi

# 生成文件名
TIMESTAMP=$(date +%Y%m%d_%H%M%S)
DESCRIPTION=$(echo "$1" | tr ' ' '_' | tr '[:upper:]' '[:lower:]')
FILENAME="${TIMESTAMP}_${DESCRIPTION}.txt"
FILEPATH="$SNAPSHOT_DIR/$FILENAME"

# 确保目录存在
mkdir -p "$SNAPSHOT_DIR"

# 激活虚拟环境（如果存在）
if [ -f "$COMFYUI_DIR/venv/bin/activate" ]; then
    source "$COMFYUI_DIR/venv/bin/activate"
fi

# 创建快照
echo -e "${YELLOW}正在创建环境快照...${NC}"
pip freeze > "$FILEPATH"

# 统计信息
PACKAGE_COUNT=$(wc -l < "$FILEPATH")

echo -e "${GREEN}✓ 快照创建成功${NC}"
echo "  文件: $FILENAME"
echo "  路径: $FILEPATH"
echo "  包数量: $PACKAGE_COUNT"

# 显示最近的快照
echo ""
echo "最近的快照文件:"
ls -lt "$SNAPSHOT_DIR"/*.txt 2>/dev/null | head -5 | awk '{print "  " $NF}' | xargs -I {} basename {}
