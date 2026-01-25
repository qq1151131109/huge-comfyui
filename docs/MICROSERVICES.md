# ComfyUI 微服务架构完整指南

## 目录

1. [架构概述](#架构概述)
2. [快速开始](#快速开始)
3. [工作原理](#工作原理)
4. [性能优化](#性能优化)
5. [故障排查](#故障排查)
6. [高级配置](#高级配置)

---

## 架构概述

### 系统架构图

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                           ComfyUI 5环境微服务架构                            │
└─────────────────────────────────────────────────────────────────────────────┘

主服务 (GPU 0)                    微服务集群 (GPU 1-4)
┌─────────────────┐       ┌─────────────────────────────────────────────────┐
│ .venv/          │       │  ┌─────────────┐  ┌─────────────┐              │
│ python main.py  │       │  │ numpy1      │  │ transformers│              │
│ 端口: 9011      │──HTTP──│  │ 端口: 9013  │  │ _old        │              │
│                 │       │  │ GPU 1       │  │ 端口: 9014  │              │
│ ComfyUI 主服务  │       │  │ 131 节点    │  │ GPU 2       │              │
│ NumPy 2.3.5     │       │  │ NumPy 1.26  │  │ 3 节点      │              │
│ 4705 节点       │       │  └─────────────┘  └─────────────┘              │
│ (含261远程代理) │       │  ┌─────────────┐  ┌─────────────┐              │
│                 │       │  │ moviepy1    │  │ special_    │              │
│                 │       │  │ 端口: 9015  │  │ versions    │              │
│                 │       │  │ GPU 3       │  │ 端口: 9016  │              │
│                 │       │  │ 0 节点      │  │ GPU 4       │              │
│                 │       │  │ moviepy 1.x │  │ 127 节点    │              │
└─────────────────┘       │  └─────────────┘  └─────────────┘              │
        │                 └─────────────────────────────────────────────────┘
        │
        └──────────────────────────┐
                                   │
                    ┌──────────────▼──────────────┐
                    │      共享模型存储            │
                    │      (本地文件系统)          │
                    │      custom_nodes/          │
                    │      models/                │
                    └─────────────────────────────┘
```

### 环境分组

| 环境 | 虚拟环境 | NumPy | GPU | 端口 | 节点数 | 用途 |
|------|----------|-------|-----|------|--------|------|
| **main** | .venv | 2.3.5 | GPU 0 | 9011 | ~4705 | 主服务，最新依赖 |
| **numpy1** | .venv_numpy1 | 1.26.4 | GPU 1 | 9013 | ~131 | NumPy 1.x 兼容节点 |
| **transformers_old** | .venv_transformers_old | 1.26.4 | GPU 2 | 9014 | ~3 | 旧版 transformers |
| **moviepy1** | .venv_moviepy1 | 1.26.4 | GPU 3 | 9015 | ~0 | moviepy 1.x 节点 |
| **special_versions** | .venv_special_versions | 1.26.4 | GPU 4 | 9016 | ~127 | 特殊版本依赖 |

### 解决的依赖冲突

| 冲突包 | main 环境 | 其他环境 | 受影响节点 |
|--------|-----------|----------|------------|
| numpy | >=2.0 | <2.0 | controlnet_aux, Image-Filters 等 |
| transformers | >=4.46 | 4.40.1 | NTCosyVoice, Lora-Training |
| moviepy | >=2.0 | 1.0.3 | Fill-Nodes |
| open_clip_torch | >=2.29 | 2.26.1 | MMAudio, eden_comfy 等 |
| openai | >=1.57 | <1.57.2 | 多个 AI 节点 |
| modelscope | >=1.21 | <1.21.0 | 多个模型节点 |
| huggingface-hub | >=0.34 | <0.34 | 多个 HF 节点 |

### 与 Docker 方案对比

| 特性 | 虚拟环境方案 | Docker 方案 |
|------|-------------|-------------|
| 启动速度 | 快 (秒级) | 慢 (分钟级) |
| 资源占用 | 低 | 高 |
| 隔离程度 | Python 级别 | 系统级别 |
| 配置复杂度 | 简单 | 复杂 |
| GPU 访问 | 直接 | 需要 nvidia-docker |
| 调试难度 | 简单 | 较复杂 |

---

## 快速开始

### 前置要求

- Python 3.10+
- NVIDIA GPU (5 个或更多，用于完整部署)
- CUDA 12.1+
- 100GB+ 磁盘空间（每个虚拟环境约 14GB）

### 一键部署

```bash
# 1. 进入 ComfyUI 目录
cd /mnt/shenglin/huge_banana/ComfyUI

# 2. 创建虚拟环境 (首次运行)
./scripts/setup_venv.sh
# 选择 5) 全部创建

# 3. 启动所有服务
./scripts/start_services.sh

# 4. 查看状态
./scripts/status.sh

# 5. 访问 Web UI
# http://localhost:9011
```

### 手动启动（可选）

如果需要单独控制各个服务：

```bash
# 1. 启动微服务（在不同终端或后台运行）

# numpy1 服务 (GPU 1, 端口 9013)
CUDA_VISIBLE_DEVICES=1 SERVICE_ENVIRONMENT=numpy1 SERVICE_PORT=9013 \
  /mnt/shenglin/huge_banana/ComfyUI/.venv_numpy1/bin/python \
  /mnt/shenglin/huge_banana/ComfyUI/services/node_service.py

# transformers_old 服务 (GPU 2, 端口 9014)
CUDA_VISIBLE_DEVICES=2 SERVICE_ENVIRONMENT=transformers_old SERVICE_PORT=9014 \
  /mnt/shenglin/huge_banana/ComfyUI/.venv_transformers_old/bin/python \
  /mnt/shenglin/huge_banana/ComfyUI/services/node_service.py

# moviepy1 服务 (GPU 3, 端口 9015)
CUDA_VISIBLE_DEVICES=3 SERVICE_ENVIRONMENT=moviepy1 SERVICE_PORT=9015 \
  /mnt/shenglin/huge_banana/ComfyUI/.venv_moviepy1/bin/python \
  /mnt/shenglin/huge_banana/ComfyUI/services/node_service.py

# special_versions 服务 (GPU 4, 端口 9016)
CUDA_VISIBLE_DEVICES=4 SERVICE_ENVIRONMENT=special_versions SERVICE_PORT=9016 \
  /mnt/shenglin/huge_banana/ComfyUI/.venv_special_versions/bin/python \
  /mnt/shenglin/huge_banana/ComfyUI/services/node_service.py

# 2. 启动主 ComfyUI (GPU 0, 端口 9011)
CUDA_VISIBLE_DEVICES=0 /mnt/shenglin/huge_banana/ComfyUI/.venv/bin/python \
  /mnt/shenglin/huge_banana/ComfyUI/main.py --listen 0.0.0.0 --port 9011
```

### 停止服务

```bash
./scripts/stop_services.sh
```

### 查看日志

```bash
# 主服务日志
tail -f /tmp/comfyui_services/main.log

# 微服务日志
tail -f /tmp/comfyui_services/numpy1.log
tail -f /tmp/comfyui_services/transformers_old.log
tail -f /tmp/comfyui_services/moviepy1.log
tail -f /tmp/comfyui_services/special_versions.log
```

---

## 工作原理

### 1. 节点加载流程

```python
# 用户定义节点
class AdvancedCVNode:
    def process(self, image):
        # 使用 OpenCV 4.13 + numpy 2.x
        ...

# 系统自动包装（透明）
@auto_proxy_node
class AdvancedCVNode:  # ← 自动路由到 gpu_media 服务
    ...
```

### 2. 执行流程

```
用户请求 (Web UI)
     ↓
工作流引擎
     ↓
节点 A (主环境) ──→ 本地执行
     ↓
节点 B (gpu_media) ──→ HTTP → localhost:9012
     ↓
节点 C (主环境) ──→ 本地执行
     ↓
结果返回
```

### 3. 数据传递

**同环境传递（快）：**
```python
# 零拷贝，直接内存引用
output = node_a.process(input)  # 主环境
result = node_b.process(output)  # 主环境
```

**跨环境传递（需序列化）：**
```python
# 主环境 → gpu_media 环境
output = node_a.process(input)          # 主环境
serialized = pickle.dumps(output)        # 序列化 (~10ms)
# ---- HTTP 传输 ----
result = gpu_media_service.execute(...)  # gpu_media 环境
```

### 4. 性能数据

| 操作 | 延迟 | 说明 |
|------|------|------|
| 同环境执行 | <1ms | 内存引用 |
| 跨环境（小图） | ~50ms | 512×512 图像 |
| 跨环境（大图） | ~200ms | 2048×2048 图像 |
| HTTP 开销 | ~5ms | 本地网络往返 |

---

## 性能优化

### 1. 工作流优化

**不好的工作流（频繁切换）：**
```
LoadImage (main)
  ↓
NodeA (main)
  ↓ [切换 +50ms]
NodeB (gpu_media)
  ↓ [切换 +50ms]
NodeC (main)
  ↓ [切换 +50ms]
NodeD (gpu_media)
  ↓ [切换 +50ms]
SaveImage (main)

总延迟: ~200ms
```

**好的工作流（减少切换）：**
```
LoadImage (main)
  ↓
NodeA (main)
  ↓
NodeC (main)
  ↓ [切换 +50ms]
NodeB (gpu_media)
  ↓
NodeD (gpu_media)
  ↓ [切换 +50ms]
SaveImage (main)

总延迟: ~100ms
```

### 2. GPU 分配优化

默认配置：
- GPU 0: 主 ComfyUI 服务
- GPU 1: gpu_media 服务
- GPU 2: numpy1_gpu 服务

如需调整，编辑 `scripts/start_services.sh` 中的 `CUDA_VISIBLE_DEVICES`。

---

## 故障排查

### 问题1: 服务启动失败

```bash
# 检查日志
tail -f /tmp/comfyui_services/numpy1.log
tail -f /tmp/comfyui_services/transformers_old.log
tail -f /tmp/comfyui_services/moviepy1.log
tail -f /tmp/comfyui_services/special_versions.log

# 常见原因
# 1. 端口被占用
sudo lsof -i :9011
sudo lsof -i :9013
sudo lsof -i :9014
sudo lsof -i :9015
sudo lsof -i :9016

# 2. GPU 不可用
nvidia-smi

# 3. 虚拟环境损坏 - 重新创建
./scripts/setup_venv.sh
```

### 问题2: 节点执行超时

```python
# 增加超时时间
# core/environment_router.py
response = requests.post(
    f"{endpoint}/execute",
    json=payload,
    timeout=600  # 从 300 增加到 600 秒
)
```

### 问题3: 性能下降

```bash
# 查看服务状态
./scripts/status.sh

# 分析 GPU 使用
nvidia-smi -l 1

# 优化建议
# - 减少工作流中的环境切换
# - 启用批量处理
```

### 问题4: 节点加载失败

```bash
# 检查节点映射
cat environments/node_environment_mapping.json

# 验证各服务节点是否加载
curl http://localhost:9013/health  # numpy1
curl http://localhost:9014/health  # transformers_old
curl http://localhost:9015/health  # moviepy1
curl http://localhost:9016/health  # special_versions
```

### 问题5: 远程节点代理未加载

```bash
# 检查主服务日志中的远程代理加载信息
grep "远程节点代理" /tmp/comfyui_services/main.log

# 检查服务端点配置
cat environments/service_endpoints.json

# 确保所有微服务都在运行
./scripts/status.sh
```

---

## 高级配置

### 1. 添加新环境

1. 复制现有虚拟环境：
```bash
cp -r .venv .venv_new_env
# 修复路径
sed -i "s|.venv|.venv_new_env|g" .venv_new_env/bin/activate
sed -i "s|.venv|.venv_new_env|g" .venv_new_env/bin/pip
```

2. 安装特定依赖：
```bash
.venv_new_env/bin/pip install some_package==specific_version
```

3. 更新 `environments/service_endpoints.json`：
```json
{
  "main": "local",
  "numpy1": "http://localhost:9013",
  "transformers_old": "http://localhost:9014",
  "moviepy1": "http://localhost:9015",
  "special_versions": "http://localhost:9016",
  "new_env": "http://localhost:9017"
}
```

4. 更新 `environments/node_environment_mapping.json` 添加节点映射。

5. 更新 `scripts/start_services.sh` 添加新服务启动。

### 2. 远程服务

```json
// environments/service_endpoints.json
{
  "numpy1": "http://remote-server:9013",
  "gpu_cluster": "http://cluster.example.com:8080"
}
```

### 3. 自定义 GPU 分配

编辑 `scripts/start_services.sh`：
```bash
# 修改 CUDA_VISIBLE_DEVICES
start_service "numpy1" "$VENV_NUMPY1" 9013 0 "numpy1"  # 改为 GPU 0
start_service "transformers_old" "$VENV_TRANSFORMERS_OLD" 9014 1 "transformers_old"  # 改为 GPU 1
```

### 4. 单 GPU 部署

如果只有一个 GPU，可以让所有服务共享：
```bash
# 修改 start_services.sh 中所有服务的 GPU 为 0
start_service "numpy1" "$VENV_NUMPY1" 9013 0 "numpy1"
start_service "transformers_old" "$VENV_TRANSFORMERS_OLD" 9014 0 "transformers_old"
start_service "moviepy1" "$VENV_MOVIEPY1" 9015 0 "moviepy1"
start_service "special_versions" "$VENV_SPECIAL" 9016 0 "special_versions"
```

---

## 维护与升级

### 日常维护

```bash
# 查看服务状态
./scripts/status.sh

# 重启服务
./scripts/stop_services.sh
./scripts/start_services.sh

# 更新节点
cd custom_nodes/某节点
git pull
./scripts/stop_services.sh
./scripts/start_services.sh
```

### 升级步骤

```bash
# 1. 备份配置
cp -r environments environments.backup

# 2. 拉取更新
git pull

# 3. 重新分析依赖
python tools/analyze_node_deps.py

# 4. 重启服务
./scripts/stop_services.sh
./scripts/start_services.sh
```

---

## 文件结构

```
ComfyUI/
├── .venv/                       # 主虚拟环境 (GPU 0, NumPy 2.x)
├── .venv_numpy1/                # NumPy 1.x 虚拟环境 (GPU 1)
├── .venv_transformers_old/      # 旧版 transformers 虚拟环境 (GPU 2)
├── .venv_moviepy1/              # moviepy 1.x 虚拟环境 (GPU 3)
├── .venv_special_versions/      # 特殊版本虚拟环境 (GPU 4)
├── scripts/
│   ├── setup_venv.sh            # 创建虚拟环境
│   ├── start_services.sh        # 启动所有服务
│   ├── stop_services.sh         # 停止所有服务
│   └── status.sh                # 查看服务状态
├── services/
│   └── node_service.py          # FastAPI 微服务
├── core/
│   ├── environment_router.py    # 环境路由器
│   └── node_proxy.py            # 节点代理
├── environments/
│   ├── node_environment_mapping.json  # 节点环境映射
│   ├── service_endpoints.json         # 服务端点配置
│   ├── requirements_numpy1.txt        # numpy1 环境依赖
│   ├── requirements_transformers_old.txt
│   ├── requirements_moviepy1.txt
│   └── requirements_special_versions.txt
├── custom_nodes/                # 自定义节点目录
├── models/                      # 模型文件目录
└── docs/
    └── MICROSERVICES.md         # 本文档
```

---

## 总结

### 优点

- **启动快速** - 秒级启动，无需构建镜像
- **资源高效** - 共享系统库，占用更少内存
- **调试简单** - 直接访问日志和进程
- **GPU 直接访问** - 无需 nvidia-docker 配置
- **易于维护** - 标准 Python 虚拟环境

### 缺点

- **隔离程度较低** - 仅 Python 级别隔离
- **系统依赖共享** - 系统库冲突需手动处理

### 适用场景

- 单机多 GPU 环境
- 开发和测试环境
- 需要快速迭代的场景
- 资源受限环境

---

**版本**: 3.0.0 (5环境版)
**最后更新**: 2025-01-25
