"""
ComfyUI 环境路由器
核心组件：根据节点类型路由到不同的执行环境
"""

import json
import asyncio
import pickle
import base64
import logging
from pathlib import Path
from typing import Any, Dict, Optional, Tuple
import requests

class EnvironmentRouter:
    """环境路由器 - 统一管理所有环境切换"""

    _instance = None

    def __new__(cls, *args, **kwargs):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self, config_path: str = None):
        if hasattr(self, '_initialized') and self._initialized:
            return

        if config_path is None:
            config_path = Path(__file__).parent.parent / "environments"
        self.config_path = Path(config_path)
        self.node_to_env = {}  # 节点名 -> 环境名
        self.env_to_nodes = {}  # 环境名 -> 节点目录列表
        self.service_endpoints = {}
        self.service_health = {}  # 服务健康状态
        self.performance_stats = {
            "remote_calls": 0,
            "local_calls": 0,
            "total_latency": 0,
            "errors": 0
        }
        self._load_config()
        self._initialized = True
        logging.info(f"✅ 环境路由器初始化完成，已配置 {len(self.node_to_env)} 个节点的路由")

    def _load_config(self):
        """加载配置"""
        # 加载节点映射
        mapping_file = self.config_path / "node_environment_mapping.json"
        if mapping_file.exists():
            with open(mapping_file, 'r') as f:
                data = json.load(f)

            for env, nodes in data.items():
                if env == "main":
                    continue  # main 环境不需要路由
                if isinstance(nodes, list):
                    self.env_to_nodes[env] = nodes
                    for node_dir in nodes:
                        self.node_to_env[node_dir] = env

        # 加载服务端点
        endpoints_file = self.config_path / "service_endpoints.json"
        if endpoints_file.exists():
            with open(endpoints_file, 'r') as f:
                self.service_endpoints = json.load(f)
        else:
            self.service_endpoints = {
                "main": "local",
                "gpu_media": "http://localhost:9012",
                "numpy1_gpu": "http://localhost:9013"
            }

    def get_environment_for_node_dir(self, node_dir_name: str) -> Optional[str]:
        """根据节点目录名获取环境"""
        return self.node_to_env.get(node_dir_name)

    def should_skip_local_load(self, node_dir_name: str) -> bool:
        """判断是否应该跳过本地加载（由远程服务处理）"""
        env = self.node_to_env.get(node_dir_name)
        if env is None:
            return False
        # 检查远程服务是否可用
        return self.is_service_available(env)

    def is_service_available(self, env: str) -> bool:
        """检查服务是否可用"""
        if env not in self.service_endpoints:
            return False
        endpoint = self.service_endpoints[env]
        if endpoint == "local":
            return True

        # 检查缓存的健康状态
        if env in self.service_health:
            return self.service_health[env]

        # 检查服务健康（禁用代理）
        try:
            response = requests.get(
                f"{endpoint}/health",
                timeout=10,
                proxies={"http": None, "https": None}
            )
            healthy = response.status_code == 200
            self.service_health[env] = healthy
            if healthy:
                logging.info(f"远程服务可用: {env} ({endpoint})")
            return healthy
        except Exception as e:
            logging.warning(f"远程服务不可用: {env} ({endpoint}): {e}")
            self.service_health[env] = False
            return False

    def get_remote_node_info(self, env: str) -> Dict:
        """从远程服务获取节点信息"""
        endpoint = self.service_endpoints.get(env)
        if not endpoint or endpoint == "local":
            return {}

        try:
            response = requests.get(
                f"{endpoint}/nodes",
                timeout=30,
                proxies={"http": None, "https": None}
            )
            if response.status_code == 200:
                return response.json()
        except Exception as e:
            logging.warning(f"获取远程节点信息失败 ({env}): {e}")
        return {}

    def execute_remote_node(
        self,
        env: str,
        node_class_name: str,
        method_name: str,
        args: Tuple,
        kwargs: Dict
    ) -> Any:
        """在远程服务执行节点（同步版本）"""
        import time
        start_time = time.time()

        endpoint = self.service_endpoints.get(env)
        if not endpoint or endpoint == "local":
            raise ValueError(f"环境 {env} 没有配置远程端点")

        # 序列化数据
        payload = {
            "node_class": node_class_name,
            "method": method_name,
            "args": base64.b64encode(pickle.dumps(args)).decode(),
            "kwargs": base64.b64encode(pickle.dumps(kwargs)).decode(),
        }

        try:
            response = requests.post(
                f"{endpoint}/execute",
                json=payload,
                timeout=300,
                proxies={"http": None, "https": None}
            )

            if response.status_code != 200:
                self.performance_stats["errors"] += 1
                error_detail = response.json().get("detail", response.text)
                raise Exception(f"远程服务错误: {error_detail}")

            # 反序列化结果
            result_data = response.json()
            result = pickle.loads(base64.b64decode(result_data["result"]))

            # 更新统计
            self.performance_stats["remote_calls"] += 1
            self.performance_stats["total_latency"] += time.time() - start_time

            return result

        except requests.exceptions.RequestException as e:
            self.performance_stats["errors"] += 1
            self.service_health[env] = False
            raise Exception(f"远程服务连接失败 ({env}): {e}")

    async def execute_remote_node_async(
        self,
        env: str,
        node_class_name: str,
        method_name: str,
        args: Tuple,
        kwargs: Dict
    ) -> Any:
        """在远程服务执行节点（异步版本）"""
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(
            None,
            lambda: self.execute_remote_node(env, node_class_name, method_name, args, kwargs)
        )

    def get_stats(self) -> Dict:
        """获取性能统计"""
        stats = self.performance_stats.copy()
        if stats["remote_calls"] > 0:
            stats["avg_latency"] = stats["total_latency"] / stats["remote_calls"]
        else:
            stats["avg_latency"] = 0
        stats["service_health"] = self.service_health.copy()
        return stats

    def refresh_service_health(self):
        """刷新所有服务的健康状态"""
        self.service_health.clear()
        for env in self.service_endpoints:
            if self.service_endpoints[env] != "local":
                self.is_service_available(env)


# 全局路由器实例
_router: Optional[EnvironmentRouter] = None

def get_router() -> EnvironmentRouter:
    """获取全局路由器"""
    global _router
    if _router is None:
        _router = EnvironmentRouter()
    return _router

def init_router(config_path: str = None) -> EnvironmentRouter:
    """初始化路由器"""
    global _router
    _router = EnvironmentRouter(config_path)
    return _router
