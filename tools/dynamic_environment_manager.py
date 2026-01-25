#!/usr/bin/env python3
"""
动态环境管理器
根据分析结果自动生成环境配置和 Docker 文件
"""

import json
from pathlib import Path
from typing import Dict, List
from jinja2 import Template

class DynamicEnvironmentManager:
    """动态环境管理器 - 自动生成环境配置"""

    def __init__(self, analysis_report_path: str, output_dir: str):
        self.analysis_path = Path(analysis_report_path)
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

        # 加载分析报告
        with open(self.analysis_path, 'r') as f:
            self.report = json.load(f)

    def generate_all(self):
        """生成所有配置文件"""
        print("🏗️  动态环境管理器")
        print("="*60)

        # 1. 生成 requirements 文件
        print("\n📦 生成 requirements 文件...")
        self._generate_requirements()

        # 2. 生成 Dockerfile
        print("\n🐳 生成 Dockerfile...")
        self._generate_dockerfiles()

        # 3. 生成 docker-compose.yml
        print("\n📝 生成 docker-compose.yml...")
        self._generate_docker_compose()

        # 4. 生成环境映射
        print("\n🗺️  生成节点环境映射...")
        self._generate_node_mapping()

        # 5. 生成启动脚本
        print("\n🚀 生成启动脚本...")
        self._generate_start_scripts()

        print("\n✅ 所有配置文件生成完成!")

    def _generate_requirements(self):
        """为每个环境生成 requirements.txt"""
        for env_name, env_data in self.report['groups'].items():
            req_file = self.output_dir / f"requirements_{env_name}.txt"

            # 收集该环境所有节点的依赖
            all_deps = set()
            node_names = env_data['nodes']

            # 从详细报告中获取每个节点的依赖
            # (这里简化处理，实际需要从完整分析数据中提取)

            # 基于特征添加核心依赖
            features = env_data['features']

            with open(req_file, 'w') as f:
                f.write(f"# Environment: {env_name}\n")
                f.write(f"# Nodes: {len(node_names)}\n")
                f.write(f"# Auto-generated\n\n")

                # 核心依赖
                if '2.x' in features.get('numpy_version', set()):
                    f.write("numpy>=2.0\n")
                elif '1.x' in features.get('numpy_version', set()):
                    f.write("numpy<2.0\n")
                else:
                    f.write("numpy>=1.24.0\n")

                # Torch
                if '2.x' in features.get('torch_version', set()):
                    f.write("torch>=2.0.0\n")
                    f.write("torchvision>=0.15.0\n")
                elif '1.x' in features.get('torch_version', set()):
                    f.write("torch>=1.13.0,<2.0.0\n")
                    f.write("torchvision>=0.14.0,<0.15.0\n")

                # 其他核心包
                f.write("\n# Core packages\n")
                f.write("pillow>=10.0.0\n")
                f.write("requests>=2.31.0\n")
                f.write("tqdm>=4.65.0\n")

                # 特殊功能
                if features.get('has_gpu'):
                    f.write("\n# GPU support\n")
                    f.write("transformers>=4.30.0\n")
                    f.write("diffusers>=0.20.0\n")

                if features.get('has_audio'):
                    f.write("\n# Audio processing\n")
                    f.write("librosa>=0.10.0\n")
                    f.write("soundfile>=0.12.0\n")

                if features.get('has_video'):
                    f.write("\n# Video processing\n")
                    f.write("opencv-python>=4.8.0\n")
                    f.write("decord>=0.6.0\n")
                    f.write("moviepy>=1.0.3\n")

            print(f"  ✓ {req_file.name}")

    def _generate_dockerfiles(self):
        """为每个环境生成 Dockerfile"""
        dockerfile_template = Template('''# Dockerfile for {{ env_name }} Environment
# Auto-generated

FROM nvidia/cuda:{{ cuda_version }}-cudnn{{ cudnn_version }}-runtime-ubuntu22.04

ENV DEBIAN_FRONTEND=noninteractive
ENV PYTHONUNBUFFERED=1
ENV SERVICE_ENVIRONMENT={{ env_name }}

# 系统依赖
RUN apt-get update && apt-get install -y \\
    python3.12 python3.12-venv python3-pip \\
    git wget curl ffmpeg \\
    libsm6 libxext6 libxrender-dev libgomp1 \\
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# 复制 requirements
COPY environments/requirements_{{ env_name }}.txt /app/requirements.txt
{% if needs_base %}
COPY requirements/base.txt /app/requirements_base.txt
RUN pip3 install --no-cache-dir -r /app/requirements_base.txt
{% endif %}

# 安装依赖
RUN pip3 install --no-cache-dir -r /app/requirements.txt

{% if additional_packages %}
# 额外包
RUN pip3 install --no-cache-dir {{ additional_packages }}
{% endif %}

# 复制服务代码
COPY services/node_service.py /app/service.py
COPY core/ /app/core/

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \\
    CMD curl -f http://localhost:8000/health || exit 1

CMD ["python3", "service.py"]
''')

        docker_dir = Path("docker")
        docker_dir.mkdir(exist_ok=True)

        for env_name, env_data in self.report['groups'].items():
            features = env_data['features']

            # 确定 CUDA 版本（使用实际存在的版本）
            cuda_version = "12.4.0" if features.get('has_gpu') else "12.4.0"
            cudnn_version = "9" if features.get('has_gpu') else "8"

            # 额外包
            additional = []
            if 'fastapi' not in features.get('primary_packages', {}):
                additional.extend(['fastapi', 'uvicorn', 'python-multipart'])

            dockerfile_content = dockerfile_template.render(
                env_name=env_name,
                cuda_version=cuda_version,
                cudnn_version=cudnn_version,
                needs_base=env_name != 'main',
                additional_packages=' '.join(additional) if additional else None
            )

            dockerfile_path = docker_dir / f"Dockerfile.{env_name}"
            with open(dockerfile_path, 'w') as f:
                f.write(dockerfile_content)

            print(f"  ✓ {dockerfile_path.name}")

    def _generate_docker_compose(self):
        """生成 docker-compose.yml"""
        compose_template = Template('''# ComfyUI Dynamic Multi-Environment Setup
# Auto-generated based on dependency analysis

version: '3.8'

services:
  # 主 ComfyUI 服务
  comfyui-main:
    build:
      context: .
      dockerfile: docker/Dockerfile.main
    container_name: comfyui-main
    ports:
      - "8188:8188"
    volumes:
      - ./custom_nodes:/app/custom_nodes
      - ./models:/app/models:ro
      - ./output:/app/output
      - ./input:/app/input
      - ./temp:/app/temp
      - shared-cache:/app/.cache
    environment:
      - SERVICE_MODE=main
{% for env_name in environments %}
      - {{ env_name.upper() }}_SERVICE_URL=http://{{ env_name }}-service:8000
{% endfor %}
    networks:
      - comfyui-net
    depends_on:
{% for env_name in environments %}
      - {{ env_name }}-service
{% endfor %}
    restart: unless-stopped

{% for env_name, env_data in environments.items() %}
  # {{ env_name }} 环境服务 ({{ env_data.count }} 个节点)
  {{ env_name }}-service:
    build:
      context: .
      dockerfile: docker/Dockerfile.{{ env_name }}
    container_name: comfyui-{{ env_name }}
    ports:
      - "{{ 8001 + loop.index0 }}:8000"
    volumes:
      - ./custom_nodes:/app/custom_nodes:ro
      - ./models:/app/models:ro
      - shared-cache:/app/.cache
      - ./environments:/app/environments:ro
    environment:
      - SERVICE_ENVIRONMENT={{ env_name }}
      - SERVICE_PORT=8000
    networks:
      - comfyui-net
{% if env_data.features.has_gpu %}
    deploy:
      resources:
        reservations:
          devices:
            - driver: nvidia
              count: 1
              capabilities: [gpu]
{% endif %}
    restart: unless-stopped
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/health"]
      interval: 30s
      timeout: 10s
      retries: 3

{% endfor %}
  # 监控服务
  monitoring:
    image: prom/prometheus:latest
    container_name: comfyui-monitoring
    ports:
      - "9090:9090"
    volumes:
      - ./monitoring/prometheus.yml:/etc/prometheus/prometheus.yml
      - prometheus-data:/prometheus
    networks:
      - comfyui-net
    restart: unless-stopped

  grafana:
    image: grafana/grafana:latest
    container_name: comfyui-grafana
    ports:
      - "3000:3000"
    volumes:
      - grafana-data:/var/lib/grafana
      - ./monitoring/grafana:/etc/grafana/provisioning
    networks:
      - comfyui-net
    restart: unless-stopped

networks:
  comfyui-net:
    driver: bridge

volumes:
  shared-cache:
    driver: local
  prometheus-data:
    driver: local
  grafana-data:
    driver: local
''')

        # 过滤掉主环境
        environments = {k: v for k, v in self.report['groups'].items() if k != 'main'}

        compose_content = compose_template.render(
            environments=environments
        )

        compose_path = Path("docker-compose.yml")
        with open(compose_path, 'w') as f:
            f.write(compose_content)

        print(f"  ✓ {compose_path.name}")

    def _generate_node_mapping(self):
        """生成节点到环境的映射"""
        mapping = {}

        for env_name, env_data in self.report['groups'].items():
            mapping[env_name] = env_data['nodes']

        mapping_file = self.output_dir / "node_environment_mapping.json"
        with open(mapping_file, 'w') as f:
            json.dump(mapping, f, indent=2)

        print(f"  ✓ {mapping_file.name}")

        # 生成服务端点配置
        endpoints = {"main": "local"}
        port = 8001
        for env_name in self.report['groups'].keys():
            if env_name != 'main':
                endpoints[env_name] = f"http://{env_name}-service:8000"
                port += 1

        endpoints_file = self.output_dir / "service_endpoints.json"
        with open(endpoints_file, 'w') as f:
            json.dump(endpoints, f, indent=2)

        print(f"  ✓ {endpoints_file.name}")

    def _generate_start_scripts(self):
        """生成启动脚本"""
        # 更新 deploy.sh 以支持动态环境
        deploy_script = '''#!/bin/bash
# 动态环境部署脚本
# Auto-generated

set -e

echo "🚀 ComfyUI 动态多环境部署"
echo "========================================"

# 步骤1: 运行依赖分析
echo -e "\\n📊 步骤 1/4: 分析节点依赖..."
pip install -q tomli jinja2
python3 tools/advanced_dependency_analyzer.py

# 步骤2: 生成环境配置
echo -e "\\n🏗️  步骤 2/4: 生成环境配置..."
python3 tools/dynamic_environment_manager.py

# 步骤3: 构建镜像
echo -e "\\n🐳 步骤 3/4: 构建 Docker 镜像..."
docker-compose build

# 步骤4: 启动服务
echo -e "\\n🚀 步骤 4/4: 启动服务..."
docker-compose up -d

echo -e "\\n✅ 部署完成!"
echo -e "\\n访问: http://localhost:8188"
'''

        deploy_path = Path("deploy_dynamic.sh")
        with open(deploy_path, 'w') as f:
            f.write(deploy_script)

        deploy_path.chmod(0o755)
        print(f"  ✓ {deploy_path.name}")

def main():
    analysis_report = "/home/ubuntu/shenglin/huge_banana/ComfyUI/environments/comprehensive_analysis.json"
    output_dir = "/home/ubuntu/shenglin/huge_banana/ComfyUI/environments"

    manager = DynamicEnvironmentManager(analysis_report, output_dir)
    manager.generate_all()

if __name__ == "__main__":
    main()
