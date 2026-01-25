#!/bin/bash
# ComfyUI 长期方案 - 一键部署脚本
# 考虑所有依赖冲突的全面解决方案

set -e

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

# 进度显示
TOTAL_STEPS=7
CURRENT_STEP=0

function print_header() {
    echo -e "${BLUE}"
    echo "╔═══════════════════════════════════════════════════════════╗"
    echo "║  ComfyUI 长期微服务架构方案 - 全自动部署                  ║"
    echo "║  Version 1.0.0 - 2026-01-24                              ║"
    echo "╚═══════════════════════════════════════════════════════════╝"
    echo -e "${NC}"
}

function step() {
    CURRENT_STEP=$((CURRENT_STEP + 1))
    echo -e "\n${YELLOW}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo -e "${YELLOW}步骤 ${CURRENT_STEP}/${TOTAL_STEPS}: $1${NC}"
    echo -e "${YELLOW}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}\n"
}

function success() {
    echo -e "${GREEN}✅ $1${NC}"
}

function error() {
    echo -e "${RED}❌ $1${NC}"
    exit 1
}

function warning() {
    echo -e "${YELLOW}⚠️  $1${NC}"
}

function check_command() {
    if ! command -v $1 &> /dev/null; then
        error "$1 未安装，请先安装"
    fi
}

print_header

echo "📋 这个脚本将:"
echo "  1. 安装所需的 Python 依赖"
echo "  2. 全面分析 421 个节点的依赖冲突"
echo "  3. 智能分组节点到最少环境数"
echo "  4. 动态生成环境配置和 Docker 文件"
echo "  5. 构建所有 Docker 镜像"
echo "  6. 启动所有服务"
echo "  7. 运行验证测试"
echo ""
echo "⏱️  预计耗时: 1-2 小时（取决于网络和硬件）"
echo ""

read -p "是否继续? (y/n) " -n 1 -r
echo
if [[ ! $REPLY =~ ^[Yy]$ ]]; then
    echo "取消部署"
    exit 0
fi

# ============================================================
# 步骤 1: 检查前置条件
# ============================================================
step "检查前置条件"

check_command python3
check_command docker
check_command docker-compose

# 检查 Python 版本
PY_VERSION=$(python3 -c 'import sys; print(".".join(map(str, sys.version_info[:2])))')
if (( $(echo "$PY_VERSION < 3.10" | bc -l) )); then
    error "Python 版本需要 >= 3.10，当前: $PY_VERSION"
fi
success "Python $PY_VERSION"

# 检查 Docker
DOCKER_VERSION=$(docker --version | grep -oE '[0-9]+\.[0-9]+\.[0-9]+' | head -1)
success "Docker $DOCKER_VERSION"

# 检查磁盘空间
AVAILABLE_GB=$(df -BG . | tail -1 | awk '{print $4}' | sed 's/G//')
if [ "$AVAILABLE_GB" -lt 100 ]; then
    warning "磁盘空间不足 100GB，当前可用: ${AVAILABLE_GB}GB"
    read -p "是否继续? (y/n) " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 0
    fi
else
    success "磁盘空间充足: ${AVAILABLE_GB}GB"
fi

# 检查内存
TOTAL_MEM_GB=$(free -g | awk '/^Mem:/{print $2}')
if [ "$TOTAL_MEM_GB" -lt 16 ]; then
    warning "内存较少: ${TOTAL_MEM_GB}GB (推荐 >= 32GB)"
else
    success "内存充足: ${TOTAL_MEM_GB}GB"
fi

# ============================================================
# 步骤 2: 安装 Python 依赖
# ============================================================
step "安装 Python 依赖"

pip install -q tomli jinja2 packaging requests psutil fastapi uvicorn 2>&1 | tee /tmp/pip_install.log

# 验证安装
python3 -c "import tomli, jinja2, packaging, requests" || error "依赖安装失败"
success "所有 Python 依赖已安装"

# ============================================================
# 步骤 3: 全面依赖分析
# ============================================================
step "全面依赖分析 (10-15 分钟)"

echo "正在分析 421 个节点的依赖..."
python3 tools/advanced_dependency_analyzer.py 2>&1 | tee /tmp/analysis.log

if [ ! -f "environments/comprehensive_analysis.json" ]; then
    error "依赖分析失败，请查看 /tmp/analysis.log"
fi

# 显示分析摘要
echo ""
echo "📊 分析摘要:"
python3 -c "
import json
with open('environments/comprehensive_analysis.json', 'r') as f:
    data = json.load(f)
    print(f\"  总节点数: {data.get('summary', {}).get('total_nodes', 0)}")
    print(f\"  发现冲突: {data.get('summary', {}).get('conflicts_found', 0)}")
    print(f\"  需要环境: {data.get('summary', {}).get('environments_needed', 0)}")
    for env, info in data.get('groups', {}).items():
        print(f\"    • {env}: {info.get('count', 0)} 个节点\")
" || warning "无法解析分析结果"

success "依赖分析完成"

# ============================================================
# 步骤 4: 动态生成环境配置
# ============================================================
step "动态生成环境配置"

python3 tools/dynamic_environment_manager.py 2>&1 | tee /tmp/config_gen.log

# 检查生成的文件
if [ ! -f "docker-compose.yml" ]; then
    error "配置生成失败，请查看 /tmp/config_gen.log"
fi

success "环境配置生成完成"

# 显示生成的环境
echo ""
echo "🏗️  生成的环境:"
ls docker/Dockerfile.* 2>/dev/null | sed 's/docker\/Dockerfile\./  • /' || warning "无 Dockerfile 生成"

# ============================================================
# 步骤 5: 构建 Docker 镜像
# ============================================================
step "构建 Docker 镜像 (30-60 分钟)"

echo "这一步耗时较长，将在后台运行..."
echo "日志输出到: /tmp/docker_build.log"
echo ""

# 询问是否并行构建
read -p "是否并行构建所有镜像? (y=快但耗资源, n=逐个构建) " -n 1 -r
echo

if [[ $REPLY =~ ^[Yy]$ ]]; then
    docker-compose build 2>&1 | tee /tmp/docker_build.log
else
    # 逐个构建
    for dockerfile in docker/Dockerfile.*; do
        service_name=$(basename $dockerfile | sed 's/Dockerfile\.//' | sed 's/$/-service/')
        if [ "$service_name" = "main-service" ]; then
            service_name="comfyui-main"
        fi
        echo "构建 $service_name..."
        docker-compose build $service_name 2>&1 | tee -a /tmp/docker_build.log
    done
fi

# 检查构建结果
if [ $? -ne 0 ]; then
    error "Docker 构建失败，请查看 /tmp/docker_build.log"
fi

success "所有镜像构建完成"

# 显示构建的镜像
echo ""
echo "🐳 构建的镜像:"
docker images | grep comfyui | awk '{print "  •", $1":"$2, "("$7" "$8")"}'

# ============================================================
# 步骤 6: 启动服务
# ============================================================
step "启动所有服务"

docker-compose up -d 2>&1 | tee /tmp/docker_up.log

if [ $? -ne 0 ]; then
    error "服务启动失败，请查看 /tmp/docker_up.log"
fi

success "所有服务已启动"

echo ""
echo "⏳ 等待服务就绪..."
sleep 15

# 显示服务状态
echo ""
echo "📊 服务状态:"
docker-compose ps

# ============================================================
# 步骤 7: 验证测试
# ============================================================
step "验证测试"

# 健康检查
echo "🔍 健康检查:"

# 主服务
if curl -s -f http://localhost:8188 > /dev/null 2>&1; then
    success "ComfyUI 主服务 (http://localhost:8188)"
else
    warning "ComfyUI 主服务未响应"
fi

# 监控仪表板
if curl -s -f http://localhost:8080 > /dev/null 2>&1; then
    success "监控仪表板 (http://localhost:8080)"
else
    warning "监控仪表板未响应"
fi

# 微服务健康检查
for port in $(seq 8001 8010); do
    if curl -s -f http://localhost:$port/health > /dev/null 2>&1; then
        service_info=$(curl -s http://localhost:$port/health | python3 -c "
import sys, json
try:
    data = json.load(sys.stdin)
    env = data.get('environment', {})
    print(f\"numpy={env.get('numpy_version', 'unknown')}\")
except:
    print('ok')
" || echo "ok")
        success "微服务 :$port ($service_info)"
    fi
done

# 运行测试脚本
if [ -f "test_microservices.py" ]; then
    echo ""
    echo "🧪 运行测试脚本..."
    python3 test_microservices.py 2>&1 | tee /tmp/test.log
fi

# ============================================================
# 完成
# ============================================================
echo ""
echo -e "${GREEN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "${GREEN}🎉 部署完成！${NC}"
echo -e "${GREEN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo ""
echo "📋 访问地址:"
echo "  🎨 ComfyUI Web UI:        http://localhost:8188"
echo "  📊 环境监控仪表板:         http://localhost:8080"
echo "  📈 Prometheus:            http://localhost:9090"
echo "  📉 Grafana:               http://localhost:3000 (admin/admin)"
echo ""
echo "📚 文档:"
echo "  完整指南: docs/LONG_TERM_SOLUTION.md"
echo "  执行清单: CHECKLIST.md"
echo "  快速参考: QUICKSTART.md"
echo ""
echo "🔧 常用命令:"
echo "  查看状态:     docker-compose ps"
echo "  查看日志:     docker-compose logs -f"
echo "  重启服务:     docker-compose restart"
echo "  停止服务:     docker-compose down"
echo ""
echo "📝 日志位置:"
echo "  依赖分析:     /tmp/analysis.log"
echo "  配置生成:     /tmp/config_gen.log"
echo "  Docker 构建:  /tmp/docker_build.log"
echo "  服务启动:     /tmp/docker_up.log"
echo "  测试结果:     /tmp/test.log"
echo ""
echo -e "${YELLOW}⚠️  重要提示:${NC}"
echo "  1. 首次运行可能需要下载模型，请耐心等待"
echo "  2. 如遇问题，查看对应日志文件"
echo "  3. 运行 ./diagnose.sh 进行快速诊断"
echo ""
echo -e "${GREEN}开始使用你的 ComfyUI 吧！ 🚀${NC}"
