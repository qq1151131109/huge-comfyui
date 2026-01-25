#!/bin/bash
# ComfyUI 服务停止脚本

LOG_DIR="/tmp/comfyui_services"
PID_DIR="$LOG_DIR"

# 颜色输出
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}  停止 ComfyUI 服务${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""

# 停止服务函数
stop_service() {
    local service_name=$1
    local pid_file="$PID_DIR/${service_name}.pid"

    if [ -f "$pid_file" ]; then
        local pid=$(cat "$pid_file")
        if kill -0 "$pid" 2>/dev/null; then
            kill "$pid"
            echo -e "  ${GREEN}✓ $service_name 已停止 (PID: $pid)${NC}"
        else
            echo -e "  ${YELLOW}○ $service_name 进程不存在 (PID: $pid)${NC}"
        fi
        rm -f "$pid_file"
    else
        echo -e "  ${YELLOW}○ $service_name PID 文件不存在${NC}"
    fi
}

# 停止各服务
stop_service "main"
stop_service "gpu_media"
stop_service "numpy1_gpu"

# 清理残留进程
echo ""
echo -e "${YELLOW}清理残留进程...${NC}"
pkill -f "node_service.py" 2>/dev/null && echo -e "  ${GREEN}✓ 清理 node_service 进程${NC}" || true
pkill -f "main.py.*--port 8188" 2>/dev/null && echo -e "  ${GREEN}✓ 清理 main.py 进程${NC}" || true

# 兼容旧脚本的端口
pkill -f "main.py.*--port 9011" 2>/dev/null || true

echo ""
echo -e "${GREEN}所有服务已停止${NC}"
