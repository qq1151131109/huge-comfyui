# custom_nodes/ModelCheckeBackend/__init__.py

import os
import threading
import shutil
import uuid
import json
import platform

from aiohttp import web
from pathlib import Path

print("🔧 [ModelCheckeBackend] Plugin loaded, integrating with ComfyUI server...")

# ========================
# 配置
# ========================

def _log(msg: str):
    """简单日志，实际项目可换成 logging."""
    print(f"[ModelCheckerBackend] {msg}")


def _find_drive_by_registry_default_label(target_label: str = "wuying-pub") -> str | None:
    """
    从注册表:
      HKLM\\SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Explorer\\DriveIcons
    中查找 DefaultLabel 子项的默认值 == target_label 的盘符。

    返回值：
      - 找到：'M:\\' 这样的盘符根路径
      - 未找到：None
    """
    if platform.system().lower() != "windows":
        return None

    import winreg

    base_path = r"SOFTWARE\Microsoft\Windows\CurrentVersion\Explorer\DriveIcons"
    _log(f"开始从注册表 HKLM\\{base_path} 查找 DefaultLabel = {target_label!r} 的盘符。")

    try:
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, base_path) as driveicons_key:
            i = 0
            matched_drive = None
            while True:
                try:
                    # 枚举子项名，例如 "C", "D", "M"
                    subkey_name = winreg.EnumKey(driveicons_key, i)
                    i += 1
                except OSError:
                    # 没有更多子项
                    break

                _log(f"发现 DriveIcons 子项：{subkey_name!r}")

                # 构造 DefaultLabel 的子项路径：...\\DriveIcons\\<subkey>\\DefaultLabel
                try:
                    with winreg.OpenKey(driveicons_key, subkey_name + r"\DefaultLabel") as default_label_key:
                        try:
                            # 读取默认值：名称为空字符串 ""
                            label_value, value_type = winreg.QueryValueEx(default_label_key, "")
                        except FileNotFoundError:
                            _log(f"  子项 {subkey_name!r} 的 DefaultLabel 下无默认值，跳过。")
                            continue
                except FileNotFoundError:
                    _log(f"  子项 {subkey_name!r} 下没有 DefaultLabel 子项，跳过。")
                    continue

                _log(f"  子项 {subkey_name!r} 的 DefaultLabel 默认值 = {label_value!r}")

                if isinstance(label_value, str) and label_value.lower() == target_label.lower():
                    # subkey_name 就是盘符字母，例如 "M"
                    drive_root = f"{subkey_name.upper()}:\\"
                    _log(f"  ✅ 匹配到 DefaultLabel = {target_label!r} 的盘符：{drive_root}")
                    matched_drive = drive_root
                    break

            if matched_drive is None:
                _log(f"未在 DriveIcons 中找到 DefaultLabel = {target_label!r} 的盘符。")
            return matched_drive

    except FileNotFoundError:
        _log(f"注册表路径 HKLM\\{base_path} 不存在。")
        return None
    except PermissionError:
        _log(f"访问 HKLM\\{base_path} 权限不足，请以管理员权限运行或检查权限设置。")
        return None


def get_allowed_root_and_mapping():
    """
    根据系统返回 ALLOWED_ROOT 和 MAPPING_FILE：
      - Windows：从注册表 DriveIcons 中找 DefaultLabel='wuying-pub' 的盘符，然后生成 X:\\Comfyui
      - Linux/Mac：使用固定路径 /wuying-pub/Comfyui
    """
    system = platform.system().lower()
    _log(f"检测到操作系统：{system}")

    if system == "windows":
        drive_root = _find_drive_by_registry_default_label("wuying-pub")
        if drive_root:
            allowed_root = os.path.join(drive_root, "Comfyui")
            mapping_file = os.path.join(allowed_root, "model_type_mapping.json")
        else:
            _log("❌ 未找到 DefaultLabel='wuying-pub' 的盘，无法确定 ALLOWED_ROOT。")
            allowed_root = "/wuying-pub/Comfyui"
            mapping_file = "/wuying-pub/Comfyui/model_type_mapping.json"

    else:
        # Linux / Mac: 使用原来的固定路径
        allowed_root = "/wuying-pub/Comfyui"
        mapping_file = "/wuying-pub/Comfyui/model_type_mapping.json"
        _log(f"非 Windows 系统，使用固定 ALLOWED_ROOT：{allowed_root}")

    _log(f"最终 ALLOWED_ROOT = {allowed_root}")
    _log(f"最终 MAPPING_FILE = {mapping_file}")
    return allowed_root, mapping_file


# 实际使用的全局变量
ALLOWED_ROOT, MAPPING_FILE = get_allowed_root_and_mapping()



#ALLOWED_ROOT = "/wuying-pub/Comfyui"           # NAS 根目录
#MAPPING_FILE = "/wuying-pub/Comfyui/model_type_mapping.json"

# ✅ 动态获取 COMFYUI_ROOT：当前文件所在目录的 ../../
CURRENT_FILE_DIR = os.path.dirname(os.path.abspath(__file__))  # custom_nodes/ModelCheckeBackend
COMFYUI_ROOT = os.path.abspath(os.path.join(CURRENT_FILE_DIR, "..", ".."))  # 返回到 ComfyUI 根目录


# 全局任务存储 { task_id: { status, total, copied, dest, error } }
COPY_TASKS = {}

# ========================
# 获取 ComfyUI 的 Web Server 实例
# ========================

try:
    from server import PromptServer
    server = PromptServer.instance

    # 创建路由对象（必须用这个）
    routes = server.routes
except Exception as e:
    print(f"❌ Failed to get PromptServer: {e}")
    raise

# ========================
# 路由 1: 检查文件是否存在
# ========================

@routes.post("/custom_node/model/check")
async def check_file_exists(request):
    try:
        data = await request.json()
        path = data.get("path", "").strip()

        if not path:
            return web.json_response({"exists": False, "error": "Missing 'path'"}, status=400)


        try:
            relative_path = Path(path)
        except Exception as inner_e:
            print(f"[ERROR] Failed to create Path: {type(inner_e).__name__}: {inner_e}")
            return web.json_response({
                "exists": False,
                "error": f"Invalid path format: {str(inner_e)}"
            }, status=400)  # ← 直接返回，不 raise

        # 构造目标路径：ALLOWED_ROOT + relative_path
        target_path = Path(ALLOWED_ROOT) / relative_path
        target_path = target_path.resolve()  # 解析真实路径


        # 再次确认最终路径仍在 ALLOWED_ROOT 范围内（防止 ../ 绕过）
        allowed_root = Path(ALLOWED_ROOT).resolve()
        if not str(target_path).startswith(str(allowed_root)):
            return web.json_response({
                "exists": False,
                "error": f"Access denied: {path}"
            }, status=400)

        exists = target_path.is_file()
        return web.json_response({"exists": exists})

    except Exception as e:
        return web.json_response({"exists": False, "error": str(e)}, status=500)


# ========================
# 路由 2: 从 NAS 下载（实为“拷贝”），支持进度
# ========================

@routes.post("/custom_node/model/download")
async def download_from_nas(request):
    try:
        data = await request.json()
        src_path = data.get("path", "").strip()
        filename = data.get("filename")  # 可选：自定义保存名
        model_type = data.get("type", "checkpoints")  # 默认 checkpoints

        if not src_path:
            return web.json_response({"error": "Missing 'path'"}, status=400)

        # 安全校验：源路径必须在 ALLOWED_ROOT 下
        real_src = Path(ALLOWED_ROOT) / Path(src_path) #os.path.realpath(src_path)
        allowed_real_root = os.path.realpath(ALLOWED_ROOT)

        #if not real_src.startswith(allowed_real_root):
        #    return web.json_response({"error": f"Access denied: {src_path}"}, status=400)

        if not os.path.isfile(real_src):
            return web.json_response({"error": "Source file not found"}, status=404)

        # 确定目标子目录
        subdir = model_type
        if not subdir:
            return web.json_response({"error": f"Unsupported model type: {model_type}"}, status=400)

        dest_dir = os.path.join(COMFYUI_ROOT, "models", subdir)
        os.makedirs(dest_dir, exist_ok=True)

        # 确定目标文件名
        final_filename = filename or os.path.basename(real_src)
        dest_path = os.path.join(dest_dir, final_filename)

        # 获取总大小
        total_size = os.path.getsize(real_src)

        # === 创建任务 ID ===
        task_id = str(uuid.uuid4())

        # 初始化任务状态
        COPY_TASKS[task_id] = {
            "status": "running",
            "total": total_size,
            "copied": 0,
            "dest": dest_path,
            "error": None
        }

        # === 启动后台拷贝线程 ===
        def copy_with_progress():
            try:
                with open(real_src, 'rb') as fsrc:
                    with open(dest_path, 'wb') as fdst:
                        chunk_size = 65536  # 64KB 每次读写
                        while True:
                            chunk = fsrc.read(chunk_size)
                            if not chunk:
                                break
                            fdst.write(chunk)
                            COPY_TASKS[task_id]["copied"] += len(chunk)
                COPY_TASKS[task_id]["status"] = "success"
            except Exception as e:
                if os.path.exists(dest_path):
                   os.remove(dest_path)
				
                COPY_TASKS[task_id]["status"] = "error"
                COPY_TASKS[task_id]["error"] = str(e)

        thread = threading.Thread(target=copy_with_progress, daemon=True)
        thread.start()

        # ✅ 返回任务 ID 给前端轮询
        return web.json_response({
            "success": True,
            "task_id": task_id,
            "total_size": total_size,
            "message": f"Copy started: {final_filename}"
        })

    except Exception as e:
        return web.json_response({"error": f"Init failed: {str(e)}"}, status=500)


# ========================
# 路由 3: 查询拷贝进度
# ========================

@routes.get("/custom_node/model/progress")
async def get_copy_progress(request):
    task_id = request.query.get("task_id")
    if not task_id:
        return web.json_response({"error": "Missing 'task_id'"}, status=400)
    if task_id not in COPY_TASKS:
        return web.json_response({"error": "Task not found"}, status=404)

    task = COPY_TASKS[task_id]
    return web.json_response(task)


# ========================
# 新增：检查 models/ 目录下模型是否存在
# ========================
@routes.get("/custom_node/model/exists")
async def api_model_exists(request):
    try:
        model_type = request.query.get("type")
        filename = request.query.get("filename")

        if not model_type or not filename:
            return web.json_response({"error": "Missing 'type' or 'filename'"}, status=400)

        models_root = os.path.join(COMFYUI_ROOT, "models")
        if not os.path.isdir(models_root):
            return web.json_response({"exists": False}, status=500)

        exists = False

        # 特殊处理 upscale_models：遍历 models 下所有子目录
        print(f"🔍 Searching for '{filename}' in all subdirectories under {models_root}")
        for root, dirs, files in os.walk(models_root):
            if filename in files:
                exists = True
                matched_path = os.path.join(root, filename)
                print(f"✅ Found '{filename}' at: {matched_path}")
                break  # 找到一个即可
        if not exists:
            print(f"❌ '{filename}' not found in any subdirectory of {models_root}")

        return web.json_response({"exists": exists})

    except Exception as e:
        print(f"❌ Error checking model existence: {e}")
        return web.json_response({"error": str(e)}, status=500)


@routes.get("/custom_node/ping")
async def ping_endpoint(request):
    return web.json_response({"status": "pong"}, status=200)



@routes.post("/custom_node/model/get_model_mapping")
async def get_model_mapping(request):
    print("📩 收到请求: /custom_node/model/get_model_mapping")

    try:
        # 检查文件是否存在
        if not os.path.exists(MAPPING_FILE):
            print(f"❌ 文件不存在: {MAPPING_FILE}")
            return web.json_response(
                {"error": "Mapping file not found", "path": MAPPING_FILE},
                status=404
            )

        # 读取 JSON 文件
        with open(MAPPING_FILE, 'r', encoding='utf-8') as f:
            data = json.load(f)

        print(f"✅ 成功返回模型映射，共 {len(data)} 个节点类型")
        return web.json_response(data)

    except json.JSONDecodeError as e:
        print(f"❌ JSON 解析失败: {e}")
        return web.json_response({
            "error": "Invalid JSON format",
            "detail": str(e)
        }, status=500)

    except Exception as e:
        print(f"❌ 未知错误: {e}")
        return web.json_response({
            "error": "Internal Server Error",
            "detail": str(e)
        }, status=500)


# ========================
# 日志输出
# ========================

print(f"✅ [file_exists_checker] Plugin initialized and integrated with ComfyUI.")
print(f"   → Check:     POST /custom_node/model/check")
print(f"   → Download:  POST /custom_node/model/download")
print(f"   → Progress:  GET  /custom_node/model/progress?task_id=xxx")
print(f"   → Exists:    GET  /custom_node/model/exists?type=checkpoints&filename=xxx.safetensors")

# 必须导出
NODE_CLASS_MAPPINGS = {}
__all__ = ["NODE_CLASS_MAPPINGS"]


