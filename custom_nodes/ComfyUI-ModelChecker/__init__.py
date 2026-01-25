# __init__.py
# 纯前端插件：仅加载 web/extension.js

# 指定前端扩展目录（必须）
WEB_DIRECTORY = "./web"

# 后端不注册任何节点
NODE_CLASS_MAPPINGS = {}
NODE_DISPLAY_NAME_MAPPINGS = {}

# 允许 ComfyUI 导出这些变量
__all__ = ["NODE_CLASS_MAPPINGS", "NODE_DISPLAY_NAME_MAPPINGS", "WEB_DIRECTORY"]


