#!/bin/bash
# ComfyUI 微服务架构 - 一键部署脚本

set -e

echo "🚀 ComfyUI 微服务架构部署"
echo "================================"

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# 步骤1: 检查依赖
echo -e "\n${YELLOW}步骤 1/6: 检查依赖${NC}"
command -v docker >/dev/null 2>&1 || { echo -e "${RED}❌ Docker 未安装${NC}"; exit 1; }
command -v docker-compose >/dev/null 2>&1 || { echo -e "${RED}❌ Docker Compose 未安装${NC}"; exit 1; }
command -v python3 >/dev/null 2>&1 || { echo -e "${RED}❌ Python 3 未安装${NC}"; exit 1; }
echo -e "${GREEN}✅ 依赖检查通过${NC}"

# 步骤2: 分析节点依赖
echo -e "\n${YELLOW}步骤 2/6: 分析节点依赖${NC}"
if [ ! -f "environments/node_environment_mapping.json" ]; then
    echo "📊 运行节点依赖分析..."
    pip install -q tomli
    python3 tools/analyze_node_deps.py
    echo -e "${GREEN}✅ 节点分析完成${NC}"
else
    echo -e "${GREEN}✅ 使用现有分析结果${NC}"
fi

# 步骤3: 生成配置文件
echo -e "\n${YELLOW}步骤 3/6: 生成配置文件${NC}"

# 创建服务端点配置
cat > environments/service_endpoints.json <<EOF
{
  "main": "local",
  "numpy2": "http://numpy2-service:8000",
  "legacy": "http://legacy-service:8000",
  "tensorflow": "http://tensorflow-service:8000"
}
EOF
echo -e "${GREEN}✅ 配置文件已生成${NC}"

# 步骤4: 构建 Docker 镜像
echo -e "\n${YELLOW}步骤 4/6: 构建 Docker 镜像${NC}"
read -p "是否构建 Docker 镜像? (y/n) " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    docker-compose build
    echo -e "${GREEN}✅ 镜像构建完成${NC}"
else
    echo -e "${YELLOW}⏭️  跳过镜像构建${NC}"
fi

# 步骤5: 启动服务
echo -e "\n${YELLOW}步骤 5/6: 启动服务${NC}"
read -p "是否启动所有服务? (y/n) " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    docker-compose up -d
    echo -e "${GREEN}✅ 服务已启动${NC}"

    echo -e "\n⏳ 等待服务就绪..."
    sleep 10

    # 检查服务状态
    echo -e "\n${YELLOW}检查服务状态:${NC}"
    docker-compose ps

    echo -e "\n${YELLOW}健康检查:${NC}"
    for service in numpy2-service legacy-service; do
        port=$(docker-compose port $service 8000 | cut -d: -f2)
        if curl -s -f http://localhost:$port/health > /dev/null; then
            echo -e "  ${GREEN}✅ $service${NC}"
        else
            echo -e "  ${RED}❌ $service${NC}"
        fi
    done
else
    echo -e "${YELLOW}⏭️  跳过服务启动${NC}"
fi

# 步骤6: 安装代理系统到主环境
echo -e "\n${YELLOW}步骤 6/6: 安装代理系统${NC}"
cat > custom_nodes/__init__.py <<'EOF'
# ComfyUI 节点代理系统自动加载
import sys
from pathlib import Path

# 添加核心模块路径
core_path = Path(__file__).parent.parent / "core"
if str(core_path) not in sys.path:
    sys.path.insert(0, str(core_path))

# 安装代理系统
try:
    from node_proxy import install_proxy_system
    install_proxy_system()
except Exception as e:
    print(f"⚠️  代理系统安装失败: {e}")
EOF

echo -e "${GREEN}✅ 代理系统已安装${NC}"

# 完成
echo -e "\n${GREEN}================================${NC}"
echo -e "${GREEN}🎉 部署完成!${NC}"
echo -e "${GREEN}================================${NC}"

echo -e "\n📋 服务访问地址:"
echo -e "  • ComfyUI Web UI:  http://localhost:8188"
echo -e "  • NumPy 2.x 服务:   http://localhost:8001/docs"
echo -e "  • Legacy 服务:      http://localhost:8002/docs"
echo -e "  • Grafana 监控:     http://localhost:3000 (admin/admin)"

echo -e "\n📚 常用命令:"
echo -e "  • 查看日志:        docker-compose logs -f [service-name]"
echo -e "  • 停止服务:        docker-compose down"
echo -e "  • 重启服务:        docker-compose restart"
echo -e "  • 查看状态:        docker-compose ps"

echo -e "\n⚙️  配置文件位置:"
echo -e "  • 节点映射:        environments/node_environment_mapping.json"
echo -e "  • 服务端点:        environments/service_endpoints.json"
echo -e "  • 环境配置:        docker-compose.yml"

echo -e "\n${YELLOW}⚠️  注意事项:${NC}"
echo -e "  1. 首次启动可能需要较长时间（下载镜像）"
echo -e "  2. 确保模型文件在 models/ 目录下"
echo -e "  3. GPU 需要安装 nvidia-docker2"
echo -e "  4. 查看完整文档: docs/MICROSERVICES.md"
