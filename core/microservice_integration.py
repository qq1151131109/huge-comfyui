"""
ComfyUI 微服务集成模块
在 ComfyUI 启动时初始化微服务架构
"""

import logging
import os
from pathlib import Path
from typing import Dict, Set

logger = logging.getLogger(__name__)

# 跟踪哪些节点目录应该跳过本地加载
SKIP_LOCAL_LOAD: Set[str] = set()

# 远程节点类映射
REMOTE_NODE_CLASSES: Dict[str, type] = {}

# 是否启用微服务模式
MICROSERVICE_ENABLED = False


def init_microservice_integration():
    """
    初始化微服务集成

    这个函数应该在 ComfyUI 加载自定义节点之前调用
    """
    global MICROSERVICE_ENABLED, SKIP_LOCAL_LOAD, REMOTE_NODE_CLASSES

    # 检查是否启用微服务模式
    if os.getenv("COMFYUI_DISABLE_MICROSERVICE", "").lower() in ("1", "true", "yes"):
        logger.info("微服务模式已禁用")
        return False

    try:
        from core.environment_router import init_router, get_router

        # 初始化路由器
        config_path = Path(__file__).parent.parent / "environments"
        router = init_router(str(config_path))

        # 刷新服务健康状态
        router.refresh_service_health()

        # 检查有多少服务可用
        available_services = []
        for env, endpoint in router.service_endpoints.items():
            if endpoint != "local" and router.is_service_available(env):
                available_services.append(env)

        if not available_services:
            logger.warning("没有可用的远程服务，微服务模式未启用")
            return False

        logger.info(f"可用的远程服务: {available_services}")

        # 记录需要跳过本地加载的节点目录
        for env in available_services:
            if env in router.env_to_nodes:
                for node_dir in router.env_to_nodes[env]:
                    SKIP_LOCAL_LOAD.add(node_dir)

        logger.info(f"将跳过本地加载的节点目录: {len(SKIP_LOCAL_LOAD)} 个")

        # 从远程服务加载节点代理
        from core.remote_node_proxy import load_all_remote_nodes
        REMOTE_NODE_CLASSES = load_all_remote_nodes()

        logger.info(f"已加载 {len(REMOTE_NODE_CLASSES)} 个远程节点代理")

        MICROSERVICE_ENABLED = True
        logger.info("✅ 微服务集成初始化完成")
        return True

    except Exception as e:
        logger.error(f"微服务集成初始化失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def should_skip_local_load(node_dir_name: str) -> bool:
    """
    检查是否应该跳过本地加载某个节点目录

    Args:
        node_dir_name: 节点目录名（如 "ComfyUI-MMAudio"）

    Returns:
        True 如果应该跳过本地加载
    """
    if not MICROSERVICE_ENABLED:
        return False
    return node_dir_name in SKIP_LOCAL_LOAD


def get_remote_node_classes() -> Dict[str, type]:
    """
    获取所有远程节点的代理类

    Returns:
        {节点名: 代理类} 的字典
    """
    return REMOTE_NODE_CLASSES


def register_remote_nodes_to_comfyui():
    """
    将远程节点注册到 ComfyUI 的 NODE_CLASS_MAPPINGS

    这个函数应该在本地节点加载完成后调用
    """
    if not MICROSERVICE_ENABLED or not REMOTE_NODE_CLASSES:
        return

    try:
        import nodes

        # 注册远程节点
        for node_name, node_class in REMOTE_NODE_CLASSES.items():
            if node_name not in nodes.NODE_CLASS_MAPPINGS:
                nodes.NODE_CLASS_MAPPINGS[node_name] = node_class
                logger.debug(f"注册远程节点: {node_name}")

        logger.info(f"已注册 {len(REMOTE_NODE_CLASSES)} 个远程节点到 ComfyUI")

    except Exception as e:
        logger.error(f"注册远程节点失败: {e}")


def get_microservice_stats() -> Dict:
    """获取微服务统计信息"""
    if not MICROSERVICE_ENABLED:
        return {"enabled": False}

    try:
        from core.environment_router import get_router
        router = get_router()
        stats = router.get_stats()
        stats["enabled"] = True
        stats["remote_nodes_count"] = len(REMOTE_NODE_CLASSES)
        stats["skipped_local_dirs"] = len(SKIP_LOCAL_LOAD)
        return stats
    except:
        return {"enabled": True, "error": "无法获取统计信息"}
