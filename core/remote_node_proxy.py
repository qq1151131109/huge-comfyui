"""
远程节点代理
为远程服务中的节点创建本地代理类
"""

import logging
from typing import Any, Dict, List, Optional, Callable
from core.environment_router import get_router

# 存储远程节点的元数据
REMOTE_NODE_METADATA: Dict[str, Dict] = {}

# 节点类名 -> 环境名的映射
NODE_CLASS_TO_ENV: Dict[str, str] = {}


class RemoteNodeProxy:
    """
    远程节点代理类
    在本地创建一个代理，实际执行时调用远程服务
    """

    def __init__(self, node_class_name: str, env: str, metadata: Dict):
        self._node_class_name = node_class_name
        self._env = env
        self._metadata = metadata
        self._router = get_router()

        # 从元数据设置 ComfyUI 需要的属性
        if 'input' in metadata:
            self.INPUT_TYPES = classmethod(lambda cls: metadata['input'])

        if 'output' in metadata:
            self.RETURN_TYPES = tuple(metadata['output'])

        if 'output_name' in metadata:
            self.RETURN_NAMES = tuple(metadata['output_name'])

        if 'output_is_list' in metadata:
            self.OUTPUT_IS_LIST = tuple(metadata['output_is_list'])

        if 'category' in metadata:
            self.CATEGORY = metadata['category']

        if 'output_node' in metadata:
            self.OUTPUT_NODE = metadata['output_node']

        if 'function' in metadata:
            self.FUNCTION = metadata['function']
        else:
            self.FUNCTION = "execute"

        if 'description' in metadata:
            self.DESCRIPTION = metadata['description']

    @classmethod
    def INPUT_TYPES(cls):
        """返回输入类型（会被实例覆盖）"""
        return {"required": {}}

    def execute(self, *args, **kwargs):
        """执行节点 - 调用远程服务"""
        return self._execute_remote(self.FUNCTION, *args, **kwargs)

    def _execute_remote(self, method_name: str, *args, **kwargs):
        """调用远程服务执行"""
        logging.debug(f"远程执行: {self._node_class_name}.{method_name} on {self._env}")
        return self._router.execute_remote_node(
            self._env,
            self._node_class_name,
            method_name,
            args,
            kwargs
        )

    def __getattr__(self, name: str):
        """动态方法调用"""
        if name.startswith('_'):
            raise AttributeError(f"'{type(self).__name__}' object has no attribute '{name}'")

        # 返回一个包装函数，调用远程方法
        def remote_method(*args, **kwargs):
            return self._execute_remote(name, *args, **kwargs)

        return remote_method


def create_remote_node_class(node_class_name: str, env: str, metadata: Dict) -> type:
    """
    为远程节点创建代理类

    Args:
        node_class_name: 节点类名
        env: 环境名
        metadata: 节点元数据（从远程服务获取）

    Returns:
        代理类
    """
    # 创建类属性
    class_attrs = {
        '_node_class_name': node_class_name,
        '_env': env,
        '_metadata': metadata,
        'FUNCTION': metadata.get('function', 'execute'),
    }

    # 设置 INPUT_TYPES
    if 'input' in metadata:
        input_data = metadata['input']
        class_attrs['INPUT_TYPES'] = classmethod(lambda cls, data=input_data: data)

    # 设置返回类型
    if 'output' in metadata:
        class_attrs['RETURN_TYPES'] = tuple(metadata['output'])

    if 'output_name' in metadata:
        class_attrs['RETURN_NAMES'] = tuple(metadata['output_name'])

    if 'output_is_list' in metadata:
        class_attrs['OUTPUT_IS_LIST'] = tuple(metadata['output_is_list'])

    if 'category' in metadata:
        class_attrs['CATEGORY'] = metadata['category']

    if 'output_node' in metadata:
        class_attrs['OUTPUT_NODE'] = metadata['output_node']

    if 'description' in metadata:
        class_attrs['DESCRIPTION'] = metadata['description']

    # 创建执行方法
    def execute_method(self, *args, **kwargs):
        router = get_router()
        return router.execute_remote_node(
            env,
            node_class_name,
            self.FUNCTION,
            args,
            kwargs
        )

    class_attrs['execute'] = execute_method

    # 如果有特定的函数名，也创建对应方法
    func_name = metadata.get('function', 'execute')
    if func_name != 'execute':
        class_attrs[func_name] = execute_method

    # 动态创建类
    proxy_class = type(
        f"RemoteProxy_{node_class_name}",
        (object,),
        class_attrs
    )

    return proxy_class


def register_remote_nodes(env: str, node_info: Dict) -> Dict[str, type]:
    """
    注册远程节点到本地

    Args:
        env: 环境名
        node_info: 从远程服务获取的节点信息

    Returns:
        节点类映射 {节点名: 代理类}
    """
    registered = {}

    nodes_list = node_info.get('nodes', [])
    nodes_metadata = node_info.get('metadata', {})

    for node_name in nodes_list:
        metadata = nodes_metadata.get(node_name, {})

        # 创建代理类
        proxy_class = create_remote_node_class(node_name, env, metadata)

        # 记录映射
        registered[node_name] = proxy_class
        NODE_CLASS_TO_ENV[node_name] = env
        REMOTE_NODE_METADATA[node_name] = metadata

        logging.debug(f"注册远程节点: {node_name} -> {env}")

    return registered


def is_remote_node(node_class_name: str) -> bool:
    """检查是否是远程节点"""
    return node_class_name in NODE_CLASS_TO_ENV


def get_node_environment(node_class_name: str) -> Optional[str]:
    """获取节点所在的环境"""
    return NODE_CLASS_TO_ENV.get(node_class_name)


def load_all_remote_nodes() -> Dict[str, type]:
    """
    从所有远程服务加载节点

    Returns:
        所有远程节点的类映射
    """
    router = get_router()
    all_nodes = {}

    for env, endpoint in router.service_endpoints.items():
        if endpoint == "local":
            continue

        if not router.is_service_available(env):
            logging.warning(f"远程服务不可用: {env} ({endpoint})")
            continue

        logging.info(f"从远程服务加载节点: {env} ({endpoint})")

        try:
            node_info = router.get_remote_node_info(env)
            if node_info:
                registered = register_remote_nodes(env, node_info)
                all_nodes.update(registered)
                logging.info(f"  已加载 {len(registered)} 个节点")
        except Exception as e:
            logging.error(f"加载远程节点失败 ({env}): {e}")

    return all_nodes
