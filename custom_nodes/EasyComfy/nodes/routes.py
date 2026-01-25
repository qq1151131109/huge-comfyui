"""
Backend API Routes using aiohttp
使用装饰器路由系统
"""

from aiohttp import web
from pathlib import Path

from .response import response_middleware

from .utils import API_PREFIX

from .scanner import auto_discover_routes

from .route_manager import RouteManager
from .route_decorator import router
from .cors_middleware import setup_cors_simple

# 导入图片路由模块（使其注册到全局 router）
# from .apis import image_routes  # noqa: F401


def setup_routes(app: web.Application):
    """
    设置路由到 ComfyUI 服务器

    Args:
        app: aiohttp web.Application 实例
    """
    print("\n=== EasyComfy 路由注册 ===")

    # 启用 CORS 跨域支持

    # 使用装饰器注册的 API 路由
    auto_discover_routes(__package__ + '.apis')
    setup_cors_simple(app)
    app.middlewares.append(response_middleware)
    router.setup_routes(app, prefix=API_PREFIX)
    # 静态文件路由
    CURRENT_DIR = Path(__file__).parent
    ROOT_DIR = CURRENT_DIR.parent
    WEBROOT = ROOT_DIR / "bundle"

    if WEBROOT.is_dir():
        app.add_routes(RouteManager.create_routes('easycomfy', WEBROOT))
        # app.add_routes(RouteManager.create_routes('easycomfy/#create', WEBROOT))
        # app.add_routes(RouteManager.create_routes('easycomfy/#generator', WEBROOT))
        print(f"  ✓ Static files: {WEBROOT}")

    print("=== 路由注册完成 ===\n")
