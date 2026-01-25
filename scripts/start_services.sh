#!/bin/bash
# ComfyUI 微服务启动脚本 (5环境版)
# 解决所有依赖冲突的完整方案

set -e

COMFYUI_ROOT="/mnt/shenglin/huge_banana/ComfyUI"
LOG_DIR="/tmp/comfyui_services"
PID_DIR="$LOG_DIR"

# 虚拟环境路径
VENV_MAIN="$COMFYUI_ROOT/.venv"
VENV_NUMPY1="$COMFYUI_ROOT/.venv_numpy1"
VENV_TRANSFORMERS_OLD="$COMFYUI_ROOT/.venv_transformers_old"
VENV_MOVIEPY1="$COMFYUI_ROOT/.venv_moviepy1"
VENV_SPECIAL="$COMFYUI_ROOT/.venv_special_versions"

# 创建日志目录
mkdir -p "$LOG_DIR"

# 颜色输出
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}  ComfyUI 5环境微服务启动脚本${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""

# 检查虚拟环境
check_venv() {
    local venv_path=$1
    local venv_name=$2
    if [ ! -f "$venv_path/bin/python" ]; then
        echo -e "${YELLOW}警告: 虚拟环境不存在: $venv_name${NC}"
        return 1
    fi
    return 0
}

echo -e "${BLUE}检查虚拟环境...${NC}"
MISSING_VENVS=()

check_venv "$VENV_MAIN" ".venv" || MISSING_VENVS+=("main")
check_venv "$VENV_NUMPY1" ".venv_numpy1" || MISSING_VENVS+=("numpy1")
check_venv "$VENV_TRANSFORMERS_OLD" ".venv_transformers_old" || MISSING_VENVS+=("transformers_old")
check_venv "$VENV_MOVIEPY1" ".venv_moviepy1" || MISSING_VENVS+=("moviepy1")
check_venv "$VENV_SPECIAL" ".venv_special_versions" || MISSING_VENVS+=("special_versions")

if [ ${#MISSING_VENVS[@]} -gt 0 ]; then
    echo -e "${YELLOW}缺少以下虚拟环境: ${MISSING_VENVS[*]}${NC}"
    echo -e "${YELLOW}请先运行: ./scripts/setup_venv.sh${NC}"
    echo ""
fi

# 停止已有的服务
echo -e "${YELLOW}停止已有服务...${NC}"
"$COMFYUI_ROOT/scripts/stop_services.sh" 2>/dev/null || true
sleep 2

# 启动服务函数
start_service() {
    local service_name=$1
    local venv_path=$2
    local port=$3
    local gpu=$4
    local env_name=$5

    if [ ! -f "$venv_path/bin/python" ]; then
        echo -e "${YELLOW}跳过 $service_name (虚拟环境不存在)${NC}"
        return 1
    fi

    echo -e "${GREEN}启动 $service_name 服务 (端口 $port, GPU $gpu)...${NC}"

    SERVICE_ENVIRONMENT="$env_name" \
    SERVICE_PORT="$port" \
    CUDA_VISIBLE_DEVICES="$gpu" \
    nohup "$venv_path/bin/python" "$COMFYUI_ROOT/services/node_service.py" \
        > "$LOG_DIR/${service_name}.log" 2>&1 &

    local pid=$!
    echo "$pid" > "$PID_DIR/${service_name}.pid"
    echo -e "  ${BLUE}PID: $pid${NC}"
    return 0
}

# 启动所有微服务
echo ""
echo -e "${BLUE}启动微服务...${NC}"

# 1. numpy1 服务 (GPU 1, 端口 9013) - NumPy 1.x 环境
start_service "numpy1" "$VENV_NUMPY1" 9013 1 "numpy1" || true

# 2. transformers_old 服务 (GPU 2, 端口 9014) - 旧版 transformers
start_service "transformers_old" "$VENV_TRANSFORMERS_OLD" 9014 2 "transformers_old" || true

# 3. moviepy1 服务 (GPU 3, 端口 9015) - moviepy 1.x
start_service "moviepy1" "$VENV_MOVIEPY1" 9015 3 "moviepy1" || true

# 4. special_versions 服务 (GPU 4, 端口 9016) - 特殊版本
start_service "special_versions" "$VENV_SPECIAL" 9016 4 "special_versions" || true

# 等待微服务启动
echo ""
echo -e "${YELLOW}等待微服务启动 (60秒)...${NC}"
sleep 60

# 检查服务状态
check_service() {
    local port=$1
    local name=$2

    if curl --noproxy localhost -s "http://localhost:$port/health" > /dev/null 2>&1; then
        local nodes=$(curl --noproxy localhost -s "http://localhost:$port/health" | python3 -c "import sys,json; print(json.load(sys.stdin).get('nodes_loaded', 0))" 2>/dev/null || echo "?")
        echo -e "  ${GREEN}✓ $name (端口 $port) - $nodes 个节点${NC}"
        return 0
    else
        echo -e "  ${RED}✗ $name (端口 $port) 未响应${NC}"
        return 1
    fi
}

echo -e "${BLUE}检查微服务状态...${NC}"
check_service 9013 "numpy1" || true
check_service 9014 "transformers_old" || true
check_service 9015 "moviepy1" || true
check_service 9016 "special_versions" || true

# 启动主 ComfyUI 服务 (GPU 0, 端口 9011)
echo ""
echo -e "${GREEN}启动主 ComfyUI 服务 (端口 9011, GPU 0)...${NC}"
cd "$COMFYUI_ROOT"

CUDA_VISIBLE_DEVICES=0 \
nohup "$VENV_MAIN/bin/python" main.py --listen 0.0.0.0 --port 9011 \
    > "$LOG_DIR/main.log" 2>&1 &

MAIN_PID=$!
echo "$MAIN_PID" > "$PID_DIR/main.pid"
echo -e "  ${BLUE}PID: $MAIN_PID${NC}"

# 等待主服务启动
echo ""
echo -e "${YELLOW}等待主服务启动...${NC}"
sleep 30

# 检查主服务
if curl --noproxy localhost -s "http://localhost:9011/system_stats" > /dev/null 2>&1; then
    echo -e "  ${GREEN}✓ 主服务 (端口 9011) 运行正常${NC}"
else
    echo -e "  ${YELLOW}主服务正在启动中，请稍候...${NC}"
fi

echo ""
echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}  服务启动完成!${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""
echo "服务端点:"
echo "  - ComfyUI Web UI:       http://localhost:9011"
echo "  - numpy1 服务:          http://localhost:9013"
echo "  - transformers_old:     http://localhost:9014"
echo "  - moviepy1 服务:        http://localhost:9015"
echo "  - special_versions:     http://localhost:9016"
echo ""
echo "日志文件:"
echo "  - 主服务:           $LOG_DIR/main.log"
echo "  - numpy1:           $LOG_DIR/numpy1.log"
echo "  - transformers_old: $LOG_DIR/transformers_old.log"
echo "  - moviepy1:         $LOG_DIR/moviepy1.log"
echo "  - special_versions: $LOG_DIR/special_versions.log"
echo ""
echo "管理命令:"
echo "  - 查看状态: ./scripts/status.sh"
echo "  - 停止服务: ./scripts/stop_services.sh"
