"""
EasyComfy - A ComfyUI Custom Node Extension
"""

import os
import sys
import subprocess


def install_requirements():
    """自动检查并安装依赖"""
    requirements_file = os.path.join(os.path.dirname(__file__), "requirements.txt")
    
    # 检查 requirements.txt 是否存在
    if not os.path.exists(requirements_file):
        return
    
    # 读取所有依赖
    try:
        with open(requirements_file, 'r', encoding='utf-8') as f:
            requirements = [line.strip() for line in f if line.strip() and not line.startswith('#')]
    except Exception as e:
        print(f"⚠ 无法读取 requirements.txt: {e}")
        return
    
    if not requirements:
        return
    
    # 检查是否有未安装的依赖
    missing_packages = []
    for requirement in requirements:
        # 提取包名（去除版本号）
        package_name = requirement.split('==')[0].split('>=')[0].split('<=')[0].split('>')[0].split('<')[0].strip()
        try:
            __import__(package_name.replace('-', '_'))
        except ImportError:
            missing_packages.append(requirement)
    
    # 如果所有依赖都已安装，直接返回
    if not missing_packages:
        return
    
    # 安装缺失的依赖
    print("\n" + "="*50)
    print(f"正在安装 EasyComfy 缺失的依赖 ({len(missing_packages)} 个)...")
    print("="*50)
    
    try:
        subprocess.check_call([
            sys.executable, "-m", "pip", "install",
            "-r", requirements_file,
            "--no-warn-script-location"
        ])
        print("="*50)
        print("✓ EasyComfy 依赖安装完成")
        print("="*50 + "\n")
    except subprocess.CalledProcessError as e:
        print(f"⚠ 依赖安装失败: {e}")
        print(f"请手动运行: pip install -r {requirements_file}")
        print(f"缺失的包: {', '.join(missing_packages)}")


# 在导入其他模块前先安装依赖
install_requirements()

from .nodes.utils import APP_VERSION, ensure_data_folders
# from .nodes.ease_node import NODE_CLASS_MAPPINGS, NODE_DISPLAY_NAME_MAPPINGS

# Export node mappings
# __all__ = ['NODE_CLASS_MAPPINGS', 'NODE_DISPLAY_NAME_MAPPINGS']

# Plugin metadata
WEB_DIRECTORY = "./scripts"
__version__ = APP_VERSION

# Register API routes
try:
    from server import PromptServer
    from .nodes.routes import setup_routes

    # Get the server instance and setup routes
    server = PromptServer.instance
    ensure_data_folders()
    setup_routes(server.app)
    print("✓ EasyComfy plugin loaded successfully")
except Exception as e:
    print(f"⚠ EasyComfy: Failed to register routes - {e}")
