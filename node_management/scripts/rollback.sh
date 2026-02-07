#!/bin/bash
# rollback.sh - 回滚到指定环境快照
# 用法: ./rollback.sh <快照文件名>
# 示例: ./rollback.sh 20240207_143000_before_install_xxx.txt

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SNAPSHOT_DIR="$SCRIPT_DIR/../env_snapshots"
COMFYUI_DIR="$SCRIPT_DIR/../.."

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

# 检查参数
if [ -z "$1" ]; then
    echo -e "${RED}错误: 请提供快照文件名${NC}"
    echo "用法: $0 <快照文件名>"
    echo ""
    echo "可用的快照文件:"
    ls -lt "$SNAPSHOT_DIR"/*.txt 2>/dev/null | awk '{print "  " $NF}' | xargs -I {} basename {} || echo "  (无快照文件)"
    exit 1
fi

SNAPSHOT_FILE="$1"

# 如果只提供了文件名，添加目录路径
if [[ "$SNAPSHOT_FILE" != /* ]]; then
    SNAPSHOT_FILE="$SNAPSHOT_DIR/$SNAPSHOT_FILE"
fi

# 检查文件是否存在
if [ ! -f "$SNAPSHOT_FILE" ]; then
    echo -e "${RED}错误: 快照文件不存在: $SNAPSHOT_FILE${NC}"
    echo ""
    echo "可用的快照文件:"
    ls -lt "$SNAPSHOT_DIR"/*.txt 2>/dev/null | awk '{print "  " $NF}' | xargs -I {} basename {} || echo "  (无快照文件)"
    exit 1
fi

# 激活虚拟环境
if [ -f "$COMFYUI_DIR/venv/bin/activate" ]; then
    source "$COMFYUI_DIR/venv/bin/activate"
fi

# 显示快照信息
PACKAGE_COUNT=$(wc -l < "$SNAPSHOT_FILE")
echo -e "${BLUE}快照信息:${NC}"
echo "  文件: $(basename "$SNAPSHOT_FILE")"
echo "  包数量: $PACKAGE_COUNT"
echo ""

# 创建回滚前的快照
TIMESTAMP=$(date +%Y%m%d_%H%M%S)
BACKUP_FILE="$SNAPSHOT_DIR/${TIMESTAMP}_before_rollback.txt"
pip freeze > "$BACKUP_FILE"
echo -e "${YELLOW}已创建回滚前备份: $(basename "$BACKUP_FILE")${NC}"

# 确认回滚
echo ""
echo -e "${YELLOW}警告: 即将回滚环境到指定快照${NC}"
echo "这将强制重新安装所有包到快照中的版本。"
read -p "确认继续? (y/N): " confirm

if [[ "$confirm" != "y" && "$confirm" != "Y" ]]; then
    echo "已取消回滚操作"
    exit 0
fi

# 执行回滚
echo ""
echo -e "${YELLOW}正在回滚环境...${NC}"
pip install -r "$SNAPSHOT_FILE" --force-reinstall 2>&1 | tee "$SCRIPT_DIR/../logs/${TIMESTAMP}_rollback.log"

# 验证
echo ""
echo -e "${GREEN}✓ 回滚完成${NC}"
echo ""
echo "验证环境:"
pip check && echo -e "${GREEN}✓ 环境检查通过${NC}" || echo -e "${YELLOW}⚠ 存在依赖问题，请检查${NC}"
