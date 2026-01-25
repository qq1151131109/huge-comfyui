"""
节点代理包装器
自动包装需要在其他环境运行的节点
"""

import functools
import asyncio
from typing import Any, Callable
from core.environment_router import get_router

class NodeProxy:
    """节点代理：透明地将节点调用路由到正确环境"""

    def __init__(self, target_class):
        self.target_class = target_class
        self.router = get_router()
        self.is_proxy_needed = self.router.should_proxy(target_class.__name__)

        # 复制目标类的元数据
        self._copy_class_attributes()

    def _copy_class_attributes(self):
        """复制类属性（ComfyUI 需要的元数据）"""
        for attr in ['INPUT_TYPES', 'RETURN_TYPES', 'FUNCTION', 'CATEGORY',
                     'OUTPUT_NODE', 'OUTPUT_IS_LIST']:
            if hasattr(self.target_class, attr):
                setattr(self, attr, getattr(self.target_class, attr))

    def __getattr__(self, name):
        """动态属性访问"""
        if name.startswith('_'):
            # 私有属性直接访问
            return getattr(self.target_class, name)

        # 获取目标方法
        target_attr = getattr(self.target_class, name)

        if not callable(target_attr):
            return target_attr

        # 包装方法调用
        if self.is_proxy_needed:
            return self._wrap_method(name, target_attr)
        else:
            return target_attr

    def _wrap_method(self, method_name: str, original_method: Callable):
        """包装方法，使其通过路由器执行"""
        @functools.wraps(original_method)
        def wrapped(*args, **kwargs):
            # 检查是否在异步上下文
            try:
                loop = asyncio.get_event_loop()
                if loop.is_running():
                    # 异步执行
                    return asyncio.create_task(
                        self.router.execute_node(
                            self.target_class.__name__,
                            method_name,
                            args,
                            kwargs
                        )
                    )
            except RuntimeError:
                pass

            # 同步执行（阻塞）
            return asyncio.run(
                self.router.execute_node(
                    self.target_class.__name__,
                    method_name,
                    args,
                    kwargs
                )
            )

        return wrapped

def auto_proxy_node(node_class):
    """
    装饰器：自动为节点创建代理（如果需要）

    使用方法:
        @auto_proxy_node
        class MyNode:
            ...
    """
    router = get_router()

    if router.should_proxy(node_class.__name__):
        # 需要代理
        return type(
            node_class.__name__,
            (NodeProxy,),
            {'target_class': node_class}
        )(node_class)
    else:
        # 不需要代理，返回原类
        return node_class

def install_proxy_system():
    """
    安装代理系统到 ComfyUI
    修改节点加载器，自动包装所有节点
    """
    import sys
    import importlib
    from pathlib import Path

    # 获取 custom_nodes 目录
    custom_nodes_dir = Path(__file__).parent.parent / "custom_nodes"

    # Hook 导入系统
    original_import = __builtins__.__import__

    def wrapped_import(name, *args, **kwargs):
        """包装 import，自动代理节点"""
        module = original_import(name, *args, **kwargs)

        # 检查是否是 custom_nodes 模块
        if name.startswith('custom_nodes.') or 'custom_nodes' in str(getattr(module, '__file__', '')):
            # 扫描模块中的节点类
            if hasattr(module, 'NODE_CLASS_MAPPINGS'):
                mappings = module.NODE_CLASS_MAPPINGS
                for node_name, node_class in mappings.items():
                    # 自动包装
                    mappings[node_name] = auto_proxy_node(node_class)

        return module

    # 替换 import
    __builtins__.__import__ = wrapped_import

    print("✅ 节点代理系统已安装")
