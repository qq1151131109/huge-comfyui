"""
ComfyUI 微服务核心模块
"""

from core.environment_router import get_router, init_router, EnvironmentRouter
from core.microservice_integration import (
    init_microservice_integration,
    should_skip_local_load,
    get_remote_node_classes,
    register_remote_nodes_to_comfyui,
    get_microservice_stats,
    MICROSERVICE_ENABLED
)

__all__ = [
    'get_router',
    'init_router',
    'EnvironmentRouter',
    'init_microservice_integration',
    'should_skip_local_load',
    'get_remote_node_classes',
    'register_remote_nodes_to_comfyui',
    'get_microservice_stats',
    'MICROSERVICE_ENABLED'
]
