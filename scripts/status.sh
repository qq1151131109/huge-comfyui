#!/bin/bash
# ComfyUI 服务状态检查脚本

LOG_DIR="/tmp/comfyui_services"
PID_DIR="$LOG_DIR"
COMFYUI_ROOT="/mnt/shenglin/huge_banana/ComfyUI"

# 颜色输出
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}  ComfyUI 服务状态${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""

# 检查进程状态
check_process() {
    local service_name=$1
    local pid_file="$PID_DIR/${service_name}.pid"

    if [ -f "$pid_file" ]; then
        local pid=$(cat "$pid_file")
        if kill -0 "$pid" 2>/dev/null; then
            echo -e "  ${GREEN}●${NC} $service_name: ${GREEN}运行中${NC} (PID: $pid)"
            return 0
        else
            echo -e "  ${RED}●${NC} $service_name: ${RED}已停止${NC} (PID 文件存在但进程不存在)"
            return 1
        fi
    else
        echo -e "  ${YELLOW}○${NC} $service_name: ${YELLOW}未启动${NC}"
        return 1
    fi
}

# 检查 HTTP 健康状态
check_health() {
    local port=$1
    local name=$2

    local response=$(curl --noproxy localhost -s -w "%{http_code}" "http://localhost:$port/health" -o /tmp/health_$name.json 2>/dev/null)

    if [ "$response" = "200" ]; then
        echo -e "  ${GREEN}✓${NC} $name (端口 $port): ${GREEN}健康${NC}"

        # 显示详细信息
        if [ -f "/tmp/health_$name.json" ]; then
            local nodes=$(cat /tmp/health_$name.json | grep -o '"nodes_loaded":[0-9]*' | cut -d':' -f2)
            local numpy_ver=$(cat /tmp/health_$name.json | grep -o '"numpy_version":"[^"]*"' | cut -d'"' -f4)
            if [ -n "$nodes" ]; then
                echo -e "    节点数: $nodes, NumPy: $numpy_ver"
            fi
        fi
        return 0
    else
        echo -e "  ${RED}✗${NC} $name (端口 $port): ${RED}不可用${NC}"
        return 1
    fi
}

# 检查主服务 Web UI
check_webui() {
    local response=$(curl --noproxy localhost -s -w "%{http_code}" "http://localhost:8188" -o /dev/null 2>/dev/null)

    if [ "$response" = "200" ]; then
        echo -e "  ${GREEN}✓${NC} ComfyUI Web UI (端口 8188): ${GREEN}可访问${NC}"
        return 0
    else
        echo -e "  ${RED}✗${NC} ComfyUI Web UI (端口 8188): ${RED}不可访问${NC}"
        return 1
    fi
}

echo -e "${BLUE}进程状态:${NC}"
check_process "main"
check_process "gpu_media"
check_process "numpy1_gpu"

echo ""
echo -e "${BLUE}服务健康检查:${NC}"
check_webui
check_health 9012 "gpu_media"
check_health 9013 "numpy1_gpu"

echo ""
echo -e "${BLUE}虚拟环境:${NC}"
for venv in ".venv_main" ".venv_gpu_media" ".venv_numpy1_gpu"; do
    if [ -d "$COMFYUI_ROOT/$venv" ]; then
        echo -e "  ${GREEN}✓${NC} $venv: 存在"
    else
        echo -e "  ${RED}✗${NC} $venv: 不存在"
    fi
done

echo ""
echo -e "${BLUE}GPU 状态:${NC}"
if command -v nvidia-smi &> /dev/null; then
    nvidia-smi --query-gpu=index,name,memory.used,memory.total,utilization.gpu --format=csv,noheader | while read line; do
        echo "  GPU $line"
    done
else
    echo -e "  ${YELLOW}nvidia-smi 不可用${NC}"
fi

echo ""
echo -e "${BLUE}日志文件:${NC}"
for log in "main" "gpu_media" "numpy1_gpu"; do
    if [ -f "$LOG_DIR/${log}.log" ]; then
        local size=$(du -h "$LOG_DIR/${log}.log" | cut -f1)
        echo "  $log.log: $size"
    fi
done

echo ""
echo -e "${GREEN}========================================${NC}"
echo ""
echo "管理命令:"
echo "  启动服务: ./scripts/start_services.sh"
echo "  停止服务: ./scripts/stop_services.sh"
echo "  查看日志: tail -f $LOG_DIR/<service>.log"
