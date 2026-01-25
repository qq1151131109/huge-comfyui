# ComfyUI 微服务架构 - 快速参考

## 文件结构

```
ComfyUI/
├── .venv_main/              # 主虚拟环境 (GPU 0, 端口 8188)
├── .venv_gpu_media/         # GPU 媒体环境 (GPU 1, 端口 9012)
├── .venv_numpy1_gpu/        # NumPy 1.x 环境 (GPU 2, 端口 9013)
├── scripts/
│   ├── setup_venv.sh        # 创建虚拟环境
│   ├── start_services.sh    # 启动所有服务
│   ├── stop_services.sh     # 停止所有服务
│   └── status.sh            # 查看服务状态
├── services/
│   └── node_service.py      # FastAPI 微服务
├── core/
│   ├── environment_router.py # 环境路由器
│   └── node_proxy.py        # 节点代理
├── environments/
│   ├── node_environment_mapping.json
│   └── service_endpoints.json
└── docs/
    └── MICROSERVICES.md     # 完整文档
```

## 常用命令

### 首次部署
```bash
# 1. 创建虚拟环境
./scripts/setup_venv.sh

# 2. 启动服务
./scripts/start_services.sh

# 3. 访问 Web UI
# http://localhost:8188
```

### 日常管理
```bash
./scripts/start_services.sh   # 启动所有服务
./scripts/stop_services.sh    # 停止所有服务
./scripts/status.sh           # 查看服务状态
```

### 查看日志
```bash
tail -f /tmp/comfyui_services/main.log       # 主服务日志
tail -f /tmp/comfyui_services/gpu_media.log  # gpu_media 日志
tail -f /tmp/comfyui_services/numpy1_gpu.log # numpy1_gpu 日志
```

## 配置文件

### service_endpoints.json
```json
{
  "main": "local",
  "gpu_media": "http://localhost:9012",
  "numpy1_gpu": "http://localhost:9013"
}
```

### node_environment_mapping.json
```json
{
  "main": ["NodeA", "NodeB", ...],
  "gpu_media": ["NodeC", "NodeD", ...],
  "numpy1_gpu": ["NodeE", ...]
}
```

## 服务端点

| 服务 | 端口 | GPU | 用途 |
|------|------|-----|------|
| ComfyUI Web UI | 8188 | GPU 0 | 主服务 |
| gpu_media API | 9012 | GPU 1 | GPU 媒体处理 |
| numpy1_gpu API | 9013 | GPU 2 | NumPy 1.x 兼容 |

### 健康检查
```bash
curl http://localhost:9012/health
curl http://localhost:9013/health
```

## 故障排查

### 服务启动失败
```bash
# 查看日志
tail -f /tmp/comfyui_services/<service>.log

# 检查端口占用
sudo lsof -i :9012

# 检查 GPU
nvidia-smi
```

### 节点找不到
```bash
# 检查映射
cat environments/node_environment_mapping.json | grep NodeName

# 重新分析
python tools/analyze_node_deps.py
```

## 性能优化

### 工作流设计
- 将同环境节点放在一起
- 减少环境切换次数
- 避免频繁在环境间跳转

## 更新流程

```bash
# 1. 停止服务
./scripts/stop_services.sh

# 2. 拉取更新
git pull

# 3. 重新分析（如果节点有变化）
python tools/analyze_node_deps.py

# 4. 启动服务
./scripts/start_services.sh
```

## 环境说明

| 环境 | NumPy | 主要用途 | 端口 |
|------|-------|----------|------|
| main | 1.26.4 | 大部分节点 | 8188 |
| gpu_media | >=2.0 | GPU 媒体处理 | 9012 |
| numpy1_gpu | <2.0 | 老旧节点兼容 | 9013 |

## 文档链接

- 完整文档: docs/MICROSERVICES.md
- Docker 备份: backup/docker/

---

**版本**: 2.0.0 (虚拟环境版)
**最后更新**: 2026-01-25
