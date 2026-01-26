# ComfyUI 微服务架构启动指南

## 快速启动

### 方式1：使用启动脚本（推荐）

最简单的启动方式，会自动启动所有微服务和主服务：

```bash
cd /root/aigc_apps/huge-comfyui
./scripts/start_services.sh
```

**说明**：
- 自动启动4个微服务（numpy2, transformers_old, moviepy1, special_versions）
- 等待60秒让微服务完全启动
- 自动启动主ComfyUI服务
- 所有服务共享GPU 0

### 方式2：只启动主服务（快速测试）

如果只想快速测试ComfyUI，不需要微服务架构：

```bash
cd /root/aigc_apps/huge-comfyui
CUDA_VISIBLE_DEVICES=0 .venv/bin/python main.py --listen 0.0.0.0 --port 9011
```

**说明**：
- 只启动主服务，不启动微服务
- 大部分节点可以正常工作
- 启动速度更快
- 适合快速测试和开发

### 方式3：手动分步启动（完全控制）

如果需要完全控制启动过程：

```bash
cd /root/aigc_apps/huge-comfyui

# 步骤1：启动微服务（在后台运行）
CUDA_VISIBLE_DEVICES=0 SERVICE_ENVIRONMENT=numpy2 SERVICE_PORT=9013 .venv_numpy2/bin/python services/node_service.py > /tmp/numpy2.log 2>&1 &

CUDA_VISIBLE_DEVICES=0 SERVICE_ENVIRONMENT=transformers_old SERVICE_PORT=9014 .venv_transformers_old/bin/python services/node_service.py > /tmp/transformers_old.log 2>&1 &

CUDA_VISIBLE_DEVICES=0 SERVICE_ENVIRONMENT=moviepy1 SERVICE_PORT=9015 .venv_moviepy1/bin/python services/node_service.py > /tmp/moviepy1.log 2>&1 &

CUDA_VISIBLE_DEVICES=0 SERVICE_ENVIRONMENT=special_versions SERVICE_PORT=9016 .venv_special_versions/bin/python services/node_service.py > /tmp/special_versions.log 2>&1 &

# 步骤2：等待微服务启动（约30-60秒）
sleep 60

# 步骤3：启动主服务
CUDA_VISIBLE_DEVICES=0 .venv/bin/python main.py --listen 0.0.0.0 --port 9011
```

## 访问ComfyUI

启动后，通过以下方式访问：

- **本地访问**: http://localhost:9011
- **远程访问**: http://服务器IP:9011

## 服务管理

### 查看服务状态

```bash
cd /root/aigc_apps/huge-comfyui
./scripts/status.sh
```

显示内容：
- 所有服务的运行状态
- 微服务健康检查
- 虚拟环境状态
- GPU使用情况
- 日志文件大小

### 停止所有服务

```bash
cd /root/aigc_apps/huge-comfyui
./scripts/stop_services.sh
```

### 查看日志

```bash
# 主服务日志
tail -f /tmp/comfyui_services/main.log

# 微服务日志
tail -f /tmp/comfyui_services/numpy2.log
tail -f /tmp/comfyui_services/transformers_old.log
tail -f /tmp/comfyui_services/moviepy1.log
tail -f /tmp/comfyui_services/special_versions.log
```

## 微服务架构说明

### 服务端点

| 服务名称 | 端口 | NumPy版本 | 用途 |
|---------|------|----------|------|
| **main** | 9011 | 1.26.4 | 主服务，兼容大多数节点 |
| **numpy2** | 9013 | 2.4.1 | 需要NumPy 2.x的节点 |
| **transformers_old** | 9014 | 1.26.4 | 需要旧版transformers的节点 |
| **moviepy1** | 9015 | 2.4.1 | moviepy 1.x节点 |
| **special_versions** | 9016 | 2.4.1 | 特殊版本依赖节点 |

### 虚拟环境

| 环境名称 | 路径 | 说明 |
|---------|------|------|
| 主环境 | `.venv` | NumPy 1.26.4，主服务使用 |
| numpy2环境 | `.venv_numpy2` | NumPy 2.4.1 |
| transformers_old环境 | `.venv_transformers_old` | transformers 4.40.1 |
| moviepy1环境 | `.venv_moviepy1` | moviepy 1.0.3 |
| special_versions环境 | `.venv_special_versions` | 特殊版本依赖 |

## 常见问题

### Q: 启动很慢怎么办？

A: 第一次启动会加载420个自定义节点，需要2-5分钟。可以：
- 使用方式2只启动主服务，更快
- 查看日志了解加载进度：`tail -f /tmp/comfyui_services/main.log`

### Q: 某些节点加载失败？

A: 部分节点可能缺少依赖，这是正常的。可以：
- 查看日志找到缺少的依赖包
- 在对应环境中安装：`.venv/bin/pip install 包名`
- 或者忽略，大部分节点可以正常工作

### Q: 如何只使用主服务，不用微服务？

A: 使用方式2启动，只启动主服务即可。微服务是可选的，主要用于解决特定的依赖冲突。

### Q: 端口被占用怎么办？

A: 检查并停止占用端口的进程：
```bash
# 查看端口占用
lsof -i :9011

# 停止所有ComfyUI服务
./scripts/stop_services.sh
```

### Q: GPU内存不足？

A: 可以：
- 只启动主服务（方式2），不启动微服务
- 使用 `--lowvram` 参数：`python main.py --listen 0.0.0.0 --port 9011 --lowvram`

## 配置文件

- **服务端点配置**: `environments/service_endpoints.json`
- **节点环境映射**: `environments/node_environment_mapping.json`
- **环境依赖文件**: `environments/requirements_*.txt`
- **启动脚本**: `scripts/start_services.sh`
- **停止脚本**: `scripts/stop_services.sh`
- **状态检查**: `scripts/status.sh`

## 环境维护

### 重新创建虚拟环境

```bash
cd /root/aigc_apps/huge-comfyui
./scripts/setup_venv.sh
# 选择要创建的环境
```

### 更新依赖

```bash
# 更新主环境
.venv/bin/pip install --upgrade 包名

# 更新特定微服务环境
.venv_numpy2/bin/pip install --upgrade 包名
```

## 性能优化建议

1. **首次启动**：使用方式2（只启动主服务）进行快速测试
2. **生产环境**：使用方式1（完整微服务架构）确保所有节点兼容
3. **开发调试**：使用方式3（手动启动）便于查看日志和调试
4. **减少环境切换**：尽量使用同一环境的节点，减少跨环境调用

## 技术支持

- 查看完整文档：`docs/MICROSERVICES.md`
- 查看节点列表：访问Web UI后在节点面板查看
- 问题反馈：检查日志文件找到错误信息

---

**版本**: 1.0.0
**最后更新**: 2026-01-26
