import os
import importlib
import pkgutil
from pathlib import Path

def scan_modules(package_path: str, package_name: str):
    """
    自动扫描并导入指定包下的所有模块

    Args:
        package_path: 包的文件路径
        package_name: 包名
    """
    for _, module_name, is_pkg in pkgutil.iter_modules([package_path]):
        full_module_name = f"{package_name}.{module_name}"
        print(f"  ✓ Discovered module: {full_module_name}")
        # 导入模块（触发装饰器注册）
        importlib.import_module(full_module_name)

        # 递归扫描子包
        if is_pkg:
            sub_path = os.path.join(package_path, module_name)
            scan_modules(sub_path, full_module_name)


def auto_discover_routes(base_package: str):
    """
    自动发现并注册所有路由
    
    Args:
        base_package: 基础包名，如 'app.api'
    """
    # package = importlib.import_module(base_package, package='EasyComfy')
    scan_modules(str(Path(__file__).parent / "apis"), base_package)
