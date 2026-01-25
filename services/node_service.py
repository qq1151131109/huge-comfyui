"""
ComfyUI 微服务
用于运行需要特殊环境的节点
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import base64
import pickle
import sys
import importlib
import importlib.util
from pathlib import Path
from typing import Any, Dict, Optional
import os
import logging
import traceback

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="ComfyUI Node Service")

# 添加 ComfyUI 路径
COMFYUI_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(COMFYUI_ROOT))

# 节点注册表
NODE_REGISTRY: Dict[str, Any] = {}
NODE_METADATA: Dict[str, Dict] = {}

class ExecuteRequest(BaseModel):
    node_class: str
    method: str
    args: str  # base64 encoded pickle
    kwargs: str  # base64 encoded pickle

class ExecuteResponse(BaseModel):
    result: str  # base64 encoded pickle
    stats: Dict

@app.on_event("startup")
async def load_nodes():
    """启动时加载所有节点"""
    logger.info("🔄 加载节点...")

    custom_nodes_dir = COMFYUI_ROOT / "custom_nodes"

    # 获取当前服务的环境名
    current_env = os.getenv("SERVICE_ENVIRONMENT", "main")
    logger.info(f"当前环境: {current_env}")

    # 读取此环境应该加载的节点列表
    env_config = COMFYUI_ROOT / "environments" / "node_environment_mapping.json"
    if env_config.exists():
        import json
        with open(env_config, 'r') as f:
            mapping = json.load(f)

        # 加载对应的节点
        if current_env in mapping:
            nodes_to_load = mapping[current_env]
            if isinstance(nodes_to_load, list):
                for node_dir in nodes_to_load:
                    node_path = custom_nodes_dir / node_dir
                    if node_path.exists():
                        load_node_directory(node_path)
                    else:
                        logger.warning(f"节点目录不存在: {node_path}")
    else:
        logger.warning(f"配置文件不存在: {env_config}")

    logger.info(f"✅ 已加载 {len(NODE_REGISTRY)} 个节点")

def load_node_directory(node_dir: Path):
    """加载单个节点目录"""
    if not node_dir.exists():
        return

    # 查找 __init__.py
    init_file = node_dir / "__init__.py"
    if not init_file.exists():
        return

    try:
        # 动态导入
        module_name = f"custom_nodes.{node_dir.name}"
        spec = importlib.util.spec_from_file_location(module_name, init_file)
        module = importlib.util.module_from_spec(spec)
        sys.modules[module_name] = module
        spec.loader.exec_module(module)

        # 注册节点
        if hasattr(module, 'NODE_CLASS_MAPPINGS'):
            for node_name, node_class in module.NODE_CLASS_MAPPINGS.items():
                NODE_REGISTRY[node_name] = node_class

                # 提取元数据
                metadata = extract_node_metadata(node_class)
                NODE_METADATA[node_name] = metadata

                logger.info(f"  ✓ {node_name}")

    except Exception as e:
        logger.warning(f"  ✗ 加载失败 {node_dir.name}: {e}")

def extract_node_metadata(node_class) -> Dict:
    """提取节点元数据"""
    metadata = {}

    try:
        # INPUT_TYPES
        if hasattr(node_class, 'INPUT_TYPES'):
            input_types = node_class.INPUT_TYPES
            if callable(input_types):
                try:
                    metadata['input'] = input_types()
                except:
                    metadata['input'] = {}
            else:
                metadata['input'] = input_types

        # RETURN_TYPES
        if hasattr(node_class, 'RETURN_TYPES'):
            metadata['output'] = list(node_class.RETURN_TYPES)

        # RETURN_NAMES
        if hasattr(node_class, 'RETURN_NAMES'):
            metadata['output_name'] = list(node_class.RETURN_NAMES)

        # OUTPUT_IS_LIST
        if hasattr(node_class, 'OUTPUT_IS_LIST'):
            metadata['output_is_list'] = list(node_class.OUTPUT_IS_LIST)

        # CATEGORY
        if hasattr(node_class, 'CATEGORY'):
            metadata['category'] = node_class.CATEGORY

        # OUTPUT_NODE
        if hasattr(node_class, 'OUTPUT_NODE'):
            metadata['output_node'] = node_class.OUTPUT_NODE

        # FUNCTION
        if hasattr(node_class, 'FUNCTION'):
            metadata['function'] = node_class.FUNCTION

        # DESCRIPTION
        if hasattr(node_class, 'DESCRIPTION'):
            metadata['description'] = node_class.DESCRIPTION

    except Exception as e:
        logger.warning(f"提取元数据失败: {e}")

    return metadata

@app.post("/execute", response_model=ExecuteResponse)
async def execute_node(request: ExecuteRequest):
    """执行节点方法"""
    import time
    start_time = time.time()

    try:
        # 获取节点类
        if request.node_class not in NODE_REGISTRY:
            raise HTTPException(
                status_code=404,
                detail=f"Node class not found: {request.node_class}"
            )

        node_class = NODE_REGISTRY[request.node_class]

        # 反序列化参数
        args = pickle.loads(base64.b64decode(request.args))
        kwargs = pickle.loads(base64.b64decode(request.kwargs))

        # 创建实例并执行
        instance = node_class()
        method = getattr(instance, request.method, None)

        if method is None:
            # 尝试类方法
            method = getattr(node_class, request.method, None)
            if method is None:
                raise HTTPException(
                    status_code=404,
                    detail=f"Method not found: {request.method}"
                )
            result = method(*args, **kwargs)
        else:
            result = method(*args, **kwargs)

        # 序列化结果
        result_encoded = base64.b64encode(pickle.dumps(result)).decode()

        return ExecuteResponse(
            result=result_encoded,
            stats={
                "execution_time": time.time() - start_time,
                "node_class": request.node_class,
                "method": request.method
            }
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"执行失败: {traceback.format_exc()}")
        raise HTTPException(
            status_code=500,
            detail={
                "error": str(e),
                "traceback": traceback.format_exc()
            }
        )

@app.get("/health")
async def health_check():
    """健康检查"""
    import numpy as np
    import torch

    return {
        "status": "ok",
        "nodes_loaded": len(NODE_REGISTRY),
        "environment": {
            "python_version": sys.version,
            "numpy_version": np.__version__,
            "torch_version": torch.__version__,
            "service_environment": os.getenv("SERVICE_ENVIRONMENT", "unknown")
        }
    }

@app.get("/nodes")
async def list_nodes():
    """列出所有已加载的节点及其元数据"""
    return {
        "nodes": list(NODE_REGISTRY.keys()),
        "metadata": NODE_METADATA,
        "count": len(NODE_REGISTRY)
    }

@app.get("/node/{node_name}")
async def get_node_info(node_name: str):
    """获取单个节点的详细信息"""
    if node_name not in NODE_REGISTRY:
        raise HTTPException(status_code=404, detail=f"Node not found: {node_name}")

    return {
        "name": node_name,
        "metadata": NODE_METADATA.get(node_name, {})
    }

if __name__ == "__main__":
    import uvicorn

    port = int(os.getenv("SERVICE_PORT", 9012))
    logger.info(f"启动服务，端口: {port}")
    uvicorn.run(app, host="0.0.0.0", port=port)
