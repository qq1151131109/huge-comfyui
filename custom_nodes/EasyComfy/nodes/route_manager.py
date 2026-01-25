from aiohttp import web
from pathlib import Path

class RouteManager:

    @staticmethod
    def create_routes(base_path: str, app_dir: Path) -> web.RouteTableDef:
        routes = web.RouteTableDef()
        index_html = app_dir / 'index.html'

        @routes.get(f"/{base_path}")
        async def serve_html(request: web.Request) -> web.FileResponse:
            return web.FileResponse(index_html)
        
        # SPA 路由：处理所有子路由，都返回 index.html
        @routes.get(f"/{base_path}/{{path:.*}}")
        async def serve_spa_routes(request: web.Request) -> web.FileResponse:
            # 获取请求的路径
            path = request.match_info.get('path', '')
            
            # 如果请求的是静态资源文件（带扩展名），尝试返回实际文件
            if '.' in path.split('/')[-1]:
                file_path = app_dir / path
                if file_path.is_file():
                    return web.FileResponse(file_path)
            
            # 否则返回 index.html（SPA 路由）
            return web.FileResponse(index_html)

        for static_dir in ['css', 'js', 'media']:
            static_path = app_dir / static_dir
            if static_path.is_dir():
                routes.static(f"/{static_dir}/", path=static_path)

        routes.static(f"/{base_path}/", path=app_dir, show_index=False)
        return routes
