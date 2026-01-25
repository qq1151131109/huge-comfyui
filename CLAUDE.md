# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 项目概述

ComfyUI 是一个模块化的视觉 AI 引擎，使用基于节点图的界面来设计和执行 Stable Diffusion 管道。版本 0.10.0，需要 Python >=3.10。

## 常用命令

### 运行应用
```bash
python main.py                              # 默认启动 (http://127.0.0.1:8188)
python main.py --listen 0.0.0.0 --port 8188 # 指定地址端口
python main.py --lowvram                    # 低显存模式
python main.py --cpu                        # CPU 模式
python main.py --cuda-device 0              # 指定 GPU
```

### 测试
```bash
pytest                          # 运行所有测试
pytest tests-unit/              # 单元测试
pytest tests/                   # 集成测试
pytest -m "not inference"       # 排除推理测试
pytest -v -s                    # 详细输出
```

### 代码检查
```bash
ruff check .                    # Ruff 检查
pylint comfy/ comfy_execution/ comfy_api/
```

## 核心架构

### 目录结构
- `comfy/` - 核心引擎 (模型管理、采样器、SD 实现)
- `comfy_execution/` - 执行引擎 (图管理、缓存、任务队列)
- `comfy_api/` - 版本化 API 系统 (latest/, v0_0_1/, v0_0_2/)
- `app/` - 应用层 (用户管理、模型管理、前端)
- `api_server/` - API 服务器路由和服务
- `nodes.py` - 内置节点定义
- `execution.py` - 工作流执行逻辑
- `server.py` - aiohttp Web 服务器
- `main.py` - 应用入口
- `folder_paths.py` - 路径管理
- `custom_nodes/` - 自定义节点目录

### 节点系统

节点是 ComfyUI 的核心抽象。每个节点定义：

```python
from comfy.comfy_types import ComfyNodeABC, InputTypeDict, IO

class MyNode(ComfyNodeABC):
    @classmethod
    def INPUT_TYPES(cls) -> InputTypeDict:
        return {
            "required": {
                "image": (IO.IMAGE,),
                "strength": (IO.FLOAT, {"default": 1.0, "min": 0.0, "max": 2.0})
            }
        }

    RETURN_TYPES = (IO.IMAGE,)
    FUNCTION = "process"
    CATEGORY = "image/processing"

    def process(self, image, strength):
        return (processed_image,)

NODE_CLASS_MAPPINGS = {"MyNode": MyNode}
NODE_DISPLAY_NAME_MAPPINGS = {"MyNode": "My Node"}
```

**IO 类型** (`comfy_api/latest/_io.py`):
- 图像/张量: `IO.IMAGE`, `IO.LATENT`, `IO.MASK`
- 模型: `IO.MODEL`, `IO.VAE`, `IO.CLIP`, `IO.CONTROL_NET`
- 基础类型: `IO.STRING`, `IO.INT`, `IO.FLOAT`, `IO.BOOLEAN`
- 条件: `IO.CONDITIONING`

### 执行流程

```
用户提交工作流 → DynamicPrompt 解析 → 依赖图构建 (ExecutionList)
    → 缓存检查 → 节点按拓扑顺序执行 → 结果缓存 → 返回输出
```

核心文件: `execution.py`, `comfy_execution/graph.py`, `comfy_execution/caching.py`

### 模型管理

`comfy/model_management.py` 处理智能 VRAM 管理：
- 自动检测 VRAM 状态 (DISABLED, NO_VRAM, LOW_VRAM, NORMAL_VRAM, HIGH_VRAM, SHARED)
- 智能模型加载/卸载
- 支持模型补丁 (LoRA, ControlNet)

### API 版本系统

使用版本化 API，推荐使用 `comfy_api/latest/`：
- `_io.py` - IO 类型定义
- `_ui.py` - UI 组件

## 自定义节点开发

1. 在 `custom_nodes/` 下创建目录
2. 创建 `__init__.py` 定义节点类
3. 导出 `NODE_CLASS_MAPPINGS` 和 `NODE_DISPLAY_NAME_MAPPINGS`
4. 重启 ComfyUI 自动加载

## 配置文件

- `pyproject.toml` - 项目配置、Ruff/Pylint 规则
- `extra_model_paths.yaml` - 额外模型路径配置
- `requirements.txt` - Python 依赖

## 微服务架构扩展 (本地自定义)

此代码库包含自定义微服务架构用于解决依赖冲突：
- `core/environment_router.py` - 环境路由器
- `core/node_proxy.py` - 节点代理
- `services/node_service.py` - FastAPI 微服务
- `docker-compose.yml` - 多 GPU 服务编排
- `docs/MICROSERVICES.md` - 完整文档

## 网络环境

此服务器在中国，下载国外资源需要代理：
```bash
proxy-on    # 启用代理 (HTTP: 127.0.0.1:11809)
proxy-off   # 关闭代理
```
