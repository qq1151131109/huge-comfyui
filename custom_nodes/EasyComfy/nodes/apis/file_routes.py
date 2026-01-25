"""
图片接口路由
支持图片上传和显示功能
"""

import json
import uuid
import mimetypes
from pathlib import Path
from datetime import datetime
from aiohttp import web

from ..response import error

from ..utils import API_PREFIX, DATA_DIR, WORKFLOW_DIR, validate_workflow
from ..route_decorator import router
import nodes


# 图片存储目录
IMAGE_PATH = "image"
FILE_PATH = "file"
IMAGE_DIR = DATA_DIR / IMAGE_PATH
FILE_DIR = DATA_DIR / FILE_PATH


# 支持的图片格式
ALLOWED_EXTENSIONS = {'.jpg', '.jpeg', '.png', '.gif', '.bmp', '.webp', '.svg', '.json', '.mp4', '.avi', '.mkv', '.mov', '.flv', '.mpeg', '.mpg', '.m4v', '.webm', '.ts', '.wmv', '.mp3', '.wav', '.ogg', '.m4a', '.flac', '.aac', '.mid', '.midi'}
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB


def ensure_file_dir():
    """确保文件目录存在"""
    if not IMAGE_DIR.exists():
        IMAGE_DIR.mkdir(parents=True, exist_ok=True)
        print(f"  ✓ Created image directory: {IMAGE_DIR}")
    if not FILE_DIR.exists():
        FILE_DIR.mkdir(parents=True, exist_ok=True)
        print(f"  ✓ Created file directory: {FILE_DIR}")


def is_allowed_file(filename: str) -> bool:
    """检查文件扩展名是否允许"""
    return Path(filename).suffix.lower() in ALLOWED_EXTENSIONS


def generate_filename(original_filename: str) -> str:
    """生成唯一的文件名"""
    ext = Path(original_filename).suffix.lower()
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    unique_id = uuid.uuid4().hex[:8]
    return f"{timestamp}_{unique_id}{ext}"

@router.post("/workflow/upload")
async def upload_workflow(request: web.Request):
    try:
        if not WORKFLOW_DIR.exists():
            WORKFLOW_DIR.mkdir(parents=True, exist_ok=True)
            print(f"  ✓ Created file directory: {FILE_DIR}")

        # 读取表单数据
        reader = await request.multipart()
        field = await reader.next()

        if field is None:
            return error(400, "No file uploaded")

        # 检查是否是文件字段
        if field.name != 'file':
            return error(400, "Field name must be 'file'")

        # 获取原始文件名
        original_filename = field.filename
        if not original_filename:
            return error(400, "Filename is required")

        # 检查文件类型
        if (Path(original_filename).suffix.lower() not in {'.json'}):
            return error(400, f"File type not allowed. Allowed types: {', '.join(ALLOWED_EXTENSIONS)}")

        # 生成唯一文件名
        file_path = WORKFLOW_DIR / original_filename

        # 读取并保存文件
        size = 0
        fileContent = ''
        with open(file_path, 'wb') as f:
            while True:
                chunk = await field.read_chunk()
                if not chunk:
                    break
                size += len(chunk)

                # 检查文件大小
                if size > MAX_FILE_SIZE:
                    # 删除已写入的文件
                    f.close()
                    file_path.unlink()
                    return error(400, f"File too large. Max size: {MAX_FILE_SIZE / 1024 / 1024}MB")

                f.write(chunk)
                fileContent += chunk.decode('utf-8')

        def unlink():
            if file_path.exists:
                file_path.unlink()
        try:
            jsonContent = json.loads(fileContent)
        except Exception as e:
            unlink()
            return error(400, '无效JSON')
        
        res, message = validate_workflow(jsonContent)
        if not res:
            unlink()
            return error(400, errorMessage=message, errorCode='invalid_json')
        missNodes = []
        for key, node in jsonContent.items():
            node_class = node.get("class_type", '')
            if node_class is None:
                unlink()
                error(400, f'{key}节点的class_type不能为空')
                return
            if node_class not in nodes.NODE_CLASS_MAPPINGS:
                missNodes.append(node_class)
        if len(missNodes) > 0:
            unlink()
            return error(400, errorMessage=json.dumps(missNodes), errorCode='miss_nodes')
        # 当前服务地址
        return web.json_response({
            "success": True,
            "name": original_filename,
            "fileName": original_filename,
            "url": f"workflow/{original_filename}",
            "size": size,
            "type": mimetypes.guess_type(str(file_path))[0],
            "message": "File uploaded successfully"
        })

    except Exception as e:
        return error(400, f"Upload failed: {str(e)}")

@router.get("/workflow/{filename}")
async def get_workflow_file(request):
    try:
        filename = request.match_info['filename']
        file_path = WORKFLOW_DIR / filename

        return getFile(file_path)

    except Exception as e:
        return error(400, f"Failed to retrieve file: {str(e)}")

# ============ 图片上传接口 ============
@router.post("/file/upload")
async def upload_image(request: web.Request):
    """
    图片上传接口
    POST /easycomfyui/file/upload

    Form Data:
        filename: 图片文件

    Returns:
        {
            "status": "success",
            "filename": "原始文件名",
            "saved_filename": "保存的文件名",
            "url": "/easycomfyui/image/文件名",
            "size": 文件大小(bytes)
        }
    """
    try:
        # 确保图片目录存在
        ensure_file_dir()

        # 读取表单数据
        reader = await request.multipart()
        field = await reader.next()

        if field is None:
            return error(400, "No file uploaded")

        # 检查是否是文件字段
        if field.name != 'file':
            return error(400, '缺少file')

        # 获取原始文件名
        original_filename = field.filename
        if not original_filename:
            return error(400, "Filename is required")

        # 检查文件类型
        if not is_allowed_file(original_filename):
            return error(400, f"File type not allowed. Allowed types: {', '.join(ALLOWED_EXTENSIONS)}")

        # 生成唯一文件名
        saved_filename = generate_filename(original_filename)
        if (Path(original_filename).suffix.lower() in {'.json'}):
            file_path = FILE_DIR / saved_filename
        else:
            file_path = IMAGE_DIR / saved_filename

        # 读取并保存文件
        size = 0
        with open(file_path, 'wb') as f:
            while True:
                chunk = await field.read_chunk()
                if not chunk:
                    break
                size += len(chunk)

                # 检查文件大小
                if size > MAX_FILE_SIZE:
                    # 删除已写入的文件
                    f.close()
                    file_path.unlink()
                    return error(400, f"File too large. Max size: {MAX_FILE_SIZE / 1024 / 1024}MB")

                f.write(chunk)
        # 当前服务地址
        return web.json_response({
            "success": True,
            "name": saved_filename,
            "fileName": saved_filename,
            "url": f"file/{saved_filename}",
            "size": size,
            "type": mimetypes.guess_type(str(file_path))[0],
            "message": "File uploaded successfully"
        })

    except Exception as e:
        return error(400, f"Upload failed: {str(e)}")


# ============ 显示接口 ============

@router.get("/file/{filename}")
async def get_file(request):
    """
    文件显示接口
    GET /easycomfy/file/{filename}

    Args:
        file: 文件名

    Returns:
        文件内容
    """
    try:
        filename = request.match_info['filename']
        # 根据文件扩展名选择存储目录
        file_suffix = Path(filename).suffix.lower()
        target_dir = FILE_DIR if file_suffix == '.json' else IMAGE_DIR
        file_path = target_dir / filename

        return getFile(file_path)

    except Exception as e:
        return error(400, f"Failed to retrieve file: {str(e)}")


def getFile(file_path):
    # 检查文件是否存在
    if not file_path.exists():
        return error(400, "File not found")

    # 获取文件的 MIME 类型
    mime_type, _ = mimetypes.guess_type(str(file_path))
    if mime_type is None:
        mime_type = 'application/octet-stream'

    # 返回文件
    return web.FileResponse(
        path=file_path,
        headers={
            'Content-Type': mime_type,
            'Cache-Control': 'public, max-age=31536000'  # 缓存一年
        }
    )
