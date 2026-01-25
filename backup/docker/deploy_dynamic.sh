#!/bin/bash
# 动态环境部署脚本
# Auto-generated

set -e

echo "🚀 ComfyUI 动态多环境部署"
echo "========================================"

# 步骤1: 运行依赖分析
echo -e "\n📊 步骤 1/4: 分析节点依赖..."
pip install -q tomli jinja2
python3 tools/advanced_dependency_analyzer.py

# 步骤2: 生成环境配置
echo -e "\n🏗️  步骤 2/4: 生成环境配置..."
python3 tools/dynamic_environment_manager.py

# 步骤3: 构建镜像
echo -e "\n🐳 步骤 3/4: 构建 Docker 镜像..."
docker-compose build

# 步骤4: 启动服务
echo -e "\n🚀 步骤 4/4: 启动服务..."
docker-compose up -d

echo -e "\n✅ 部署完成!"
echo -e "\n访问: http://localhost:8188"
