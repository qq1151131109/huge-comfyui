"""
CORS 跨域中间件
简单实现 CORS 支持，允许跨域请求
"""

from aiohttp import web
from typing import Callable, Awaitable


@web.middleware
async def cors_middleware(request: web.Request, handler: Callable[[web.Request], Awaitable[web.Response]]) -> web.Response:
    """
    CORS 中间件，为所有响应添加跨域头

    Args:
        request: aiohttp 请求对象
        handler: 下一个处理器

    Returns:
        添加了 CORS 头的响应
    """
    # 处理 OPTIONS 预检请求
    if request.method == "OPTIONS":
        response = web.Response()
    else:
        try:
            response = await handler(request)
        except web.HTTPException as ex:
            response = ex

    # 添加 CORS 响应头
    response.headers['Access-Control-Allow-Origin'] = '*'
    response.headers['Access-Control-Allow-Methods'] = 'GET, POST, PUT, DELETE, PATCH, OPTIONS'
    response.headers['Access-Control-Allow-Headers'] = '*'
    response.headers['Access-Control-Allow-Credentials'] = 'false'
    # response.headers['Access-Control-Max-Age'] = '3600'

    return response
def setup_cors_simple(app: web.Application):
    """
    简单的 CORS 设置，允许所有源访问
    适合开发环境使用

    Args:
        app: aiohttp web.Application 实例
    """
    middlewares_list = list(app._middlewares)
    oldLength = len(middlewares_list)
    middlewares_list = [m for m in middlewares_list if m.__name__ != 'cors_middleware']
    if len(middlewares_list) != oldLength:
        app._middlewares.clear()
        app._middlewares.extend(middlewares_list)
        app.middlewares.append(cors_middleware)
        print("  ✓ CORS enabled (allow all origins)")
