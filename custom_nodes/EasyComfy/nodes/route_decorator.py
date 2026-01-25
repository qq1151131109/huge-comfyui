"""
路由装饰器系统 - 基于注解的路由注册
支持通过装饰器自动注册路由到 aiohttp web.Application
"""

from typing import Callable, List, Optional, Dict, Any
from aiohttp import web
from functools import wraps


class RouteRegistry:
    """
    路由注册中心
    存储所有通过装饰器注册的路由信息
    """

    def __init__(self):
        self._routes: List[Dict[str, Any]] = []

    def register(
        self,
        path: str,
        method: str = "GET",
        name: Optional[str] = None,
        **kwargs
    ):
        """
        路由装饰器

        Args:
            path: 路由路径，如 "/api/hello"
            method: HTTP 方法，如 "GET", "POST", "PUT", "DELETE"
            name: 路由名称（可选）
            **kwargs: 其他参数传递给 aiohttp router

        Example:
            @router.register("/api/hello", method="GET")
            async def hello(request):
                return web.json_response({"msg": "hello"})
        """
        def decorator(handler: Callable):
            # 保存路由信息
            self._routes.append({
                "path": path,
                "method": method.upper(),
                "handler": handler,
                "name": name,
                "kwargs": kwargs
            })

            @wraps(handler)
            async def wrapper(request):
                return await handler(request)

            return wrapper

        return decorator

    def get(self, path: str, **kwargs):
        """GET 请求装饰器"""
        return self.register(path, method="GET", **kwargs)

    def post(self, path: str, **kwargs):
        """POST 请求装饰器"""
        return self.register(path, method="POST", **kwargs)

    def put(self, path: str, **kwargs):
        """PUT 请求装饰器"""
        return self.register(path, method="PUT", **kwargs)

    def delete(self, path: str, **kwargs):
        """DELETE 请求装饰器"""
        return self.register(path, method="DELETE", **kwargs)

    def patch(self, path: str, **kwargs):
        """PATCH 请求装饰器"""
        return self.register(path, method="PATCH", **kwargs)

    def route(self, path: str, methods: List[str], **kwargs):
        """
        多方法路由装饰器

        Example:
            @router.route("/api/data", methods=["GET", "POST"])
            async def data_handler(request):
                if request.method == "GET":
                    return web.json_response({"data": []})
                elif request.method == "POST":
                    return web.json_response({"status": "created"})
        """
        def decorator(handler: Callable):
            for method in methods:
                self._routes.append({
                    "path": path,
                    "method": method.upper(),
                    "handler": handler,
                    "name": kwargs.get("name"),
                    "kwargs": kwargs
                })

            @wraps(handler)
            async def wrapper(request):
                return await handler(request)

            return wrapper

        return decorator

    def setup_routes(self, app: web.Application, prefix: str = ""):
        """
        将所有注册的路由添加到 web.Application

        Args:
            app: aiohttp web.Application 实例
            prefix: 路由前缀，如 "/api" 或 "/easycomfy"
        """
        for route_info in self._routes:
            path = prefix + route_info["path"]
            method = route_info["method"]
            handler = route_info["handler"]
            name = route_info["name"]

            # 使用 aiohttp 的 router 添加路由
            if method == "GET":
                app.router.add_get(path, handler, name=name)
            elif method == "POST":
                app.router.add_post(path, handler, name=name)
            elif method == "PUT":
                app.router.add_put(path, handler, name=name)
            elif method == "DELETE":
                app.router.add_delete(path, handler, name=name)
            elif method == "PATCH":
                app.router.add_patch(path, handler, name=name)
            else:
                # 通用方法
                app.router.add_route(method, path, handler, name=name)

            print(f"  ✓ Registered: {method:6s} {path}")

        print(f"✓ Total {len(self._routes)} routes registered")

    def get_routes(self) -> List[Dict[str, Any]]:
        """获取所有注册的路由信息"""
        return self._routes.copy()

    def clear(self):
        """清空所有注册的路由"""
        self._routes.clear()


# 创建全局路由注册器实例
router = RouteRegistry()
