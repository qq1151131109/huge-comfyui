"""
图片接口路由
支持图片上传和显示功能
"""

import uuid
import mimetypes
import os
import json
from datetime import datetime
from aiohttp import web
from pathlib import Path

from ..response import success, error

from ..utils import APP_DATA_DIR, APP_VERSION
from .file_routes import WORKFLOW_DIR
from ..route_decorator import router

# ============ 应用列表 ============

@router.post("/app/list")
async def app_list(request):
    """
    应用列表
    POST /easycomfyui/api/app/list

    request:
    {
        "keywords": "应用名称",
        "sortType": "recently",  # recently / popular / rating
        "appId": "应用ID"  # 可选，用于获取单个应用
    }

    Returns:
        {
            [
                {
                    "appId": "应用ID",
                    "name": "应用名称",
                    "description": "应用描述",
                    "icon": "应用封面URL",
                    "updateTime": "应用更新日期",
                    "createTime": "应用创建日期",
                }
            ]
        }
    """
    try:
        # 获取请求参数
        data = await request.json() if request.body_exists else {}
        target_app_id = data.get("appId") if data else None
        
        # 获取项目根目录
        apps_dir = APP_DATA_DIR

        apps = []

        # 遍历apps目录下的所有子目录
        if os.path.exists(apps_dir):
            for app_dir in os.listdir(apps_dir):
                app_path = os.path.join(apps_dir, app_dir)
                if os.path.isdir(app_path):
                    config_path = os.path.join(app_path, "easyConfig.json")
                    # 检查easyConfig.json是否存在
                    if os.path.exists(config_path):
                        try:
                            with open(config_path, "r", encoding="utf-8") as f:
                                config_data = json.load(f)

                                # 提取所需字段
                                app_info = {
                                    "appId": config_data.get("id", ""),
                                    "name": config_data.get("name", ""),
                                    "description": config_data.get("description", ""),
                                    "icon": config_data.get("icon", ""),
                                    "updateTime": config_data.get("updateTime", ""),
                                    "createTime":config_data.get("createTime", "")
                                }
                                
                                # 如果指定了appId，只返回匹配的应用
                                if target_app_id:
                                    if app_info["appId"] == target_app_id:
                                        apps.append(app_info)
                                        break  # 找到目标应用后立即退出循环
                                else:
                                    apps.append(app_info)
                        except Exception as e:
                            print(
                                f"Error reading config file {config_path}: {e}")
                            continue

        return success(apps)
    except Exception as e:
        return error(errorMessage=str(e))


# ============ 应用详情 ============


@router.get("/app/detail")
async def app_detail(request):
    """
    应用详情
    POST /easycomfyui/api/app/detail

    request:
    {
        "appId": "应用ID"
    }

    Returns:
        {
            "id": "1harq",
            "name": "图生图",
            "description": "基于文本和图像生成图像",
            "inputs": [
                {
                "id": "prompt2o6q5h",
                    "type": "text",
                    "label": "提示词",
                    "default":"",
                    "class_type":"",
                    "key":"",
                    "nodePath": "30.inputs.prompt"
                },
                {
                "id": "stepperimagrs",
                    "type": "number",
                    "label": "帧数",
                    "minValue": 1,
                    "maxValue": 100,
                    "step": 1,
                    "defValue": 120,
                    "precision": 0,
                    "scaleFactor": 1,
                    "nodePath": "48.inputs.num_frames"
                }
            ]
        }
    """
    try:
        # 获取请求参数
        query = request.rel_url.query
        app_id = query.get("appId") if query else None
        
        if not app_id:
            return error(errorMessage="appId is required")
        
        # 获取项目根目录
        
        # 根据appId构建文件夹路径（文件夹名称和appId一致）
        app_dir = os.path.join(APP_DATA_DIR, app_id)
        config_path = os.path.join(app_dir, "easyConfig.json")
        
        # 检查文件夹和配置文件是否存在
        if not os.path.exists(app_dir):
            return error(errorMessage=f"App directory not found for appId: {app_id}")
        
        if not os.path.exists(config_path):
            return error(errorMessage=f"easyConfig.json not found for appId: {app_id}")
        
        # 读取并返回easyConfig.json的完整内容
        try:
            with open(config_path, "r", encoding="utf-8") as f:
                config_data = json.load(f)
                return success(config_data)
        except json.JSONDecodeError as e:
            return error(errorMessage=f"Invalid JSON format in easyConfig.json: {str(e)}")
        except Exception as e:
            return error(errorMessage=f"Error reading easyConfig.json: {str(e)}")
            
    except Exception as e:
        return error(errorMessage=str(e))

# ============ 创建应用 ============


@router.post("/app/create")
async def app_create(request):
    """
    创建应用
    POST /easycomfyui/api/app/create

    request:
    {
        "id": "应用ID（可选，不传则自动生成）",
        "name": "应用名称",
        "description": "应用描述",
        "icon": "应用图标URL（可选）",
        "inputs": [
            {
                "id": "输入ID",
                "type": "输入类型",
                "label": "输入标签",
                "default": "默认值",
                "class_type": "输入类类型",
                "key": "输入键",
                "nodePath": "节点路径"
            }
        ]
    }

    Returns:
        {
            "status": "success",
            "appId": "应用ID"
        }
    """
    try:
        # 获取请求数据
        data = await request.json()

        if not data.get('workflows'):
            return error(400, "工作流不能为空")
        workflows = data.get('workflows')
        # file_path = WORKFLOW_DIR / data.get('workflowId')
        # if not file_path.exists:
        #     return error(400, "工作流文件不存在")

        # 验证必填字段
        if not data.get("name"):
            return error(400, "应用名称不能为空")

        # 生成或使用提供的应用ID
        app_id = data.get("name") or str(uuid.uuid4())[:8]

        # 创建应用目录
        app_dir = os.path.join(APP_DATA_DIR, app_id)

        # 检查应用是否已存在
        if os.path.exists(app_dir):
            return error(400, f"应用ID {app_id} 已存在")
        try:
            # 创建应用目录
            os.makedirs(app_dir, exist_ok=True)

            # 准备配置数据
            now = datetime.now().isoformat()
            config_data = {
                "id": app_id,
                "name": data.get("name"),
                "description": data.get("description", ""),
                "icon": data.get("icon", ""),
                "inputs": data.get("inputs", []),
                "createTime": now,
                "workflowId": data.get("workflowId", ""),
                "updateTime": now
            }
            # 将工作流file_path文件移到app_dir文件夹下
            comfyPath = Path(os.path.join(app_dir, "comfy.json"))
            # workflowAPI = getWorkflowAPIJSONById(workflowId)
            comfyPath.write_text(json.dumps(workflows))
            # 保存配置文件
            config_path = os.path.join(app_dir, "easyConfig.json")
            with open(config_path, "w", encoding="utf-8") as f:
                json.dump(config_data, f, ensure_ascii=False, indent=2)
            return success({
                "appId": app_id,
                "message": "应用创建成功"
            })
        except:
            if Path(app_dir).exists:
                Path(app_dir).unlink()
            raise
    except json.JSONDecodeError:
        return error(400, "无效的JSON格式")
    except Exception as e:
        return error(400, f"创建应用失败: {str(e)}")

# ============ 更新应用 ============


@router.post("/app/update")
async def app_update(request):
    """
    更新应用
    POST /easycomfyui/api/app/update

    request:
    {
        "appId": "应用ID",
        "name": "应用名称",
        "description": "应用描述",
        "icon": "应用图标URL（可选）",
        "inputs": [
            {
                "id": "输入ID",
                "type": "输入类型",
                "label": "输入标签",
                "default": "默认值",
                "class_type": "输入类类型",
                "key": "输入键",
                "nodePath": "节点路径"
            }
        ]
    }

    Returns:
        {
        "message": "success"
        }
    """
    try:
        # 获取请求数据
        data = await request.json()

        # 验证必填字段
        app_id = data.get("appId")
        if not app_id:
            return error(400, "应用ID不能为空")

        # 获取项目根目录
        # 应用目录和配置文件路径
        app_dir = os.path.join(APP_DATA_DIR, app_id)
        config_path = os.path.join(app_dir, "easyConfig.json")

        # 检查应用是否存在
        if not os.path.exists(app_dir):
            return error(400, f"应用ID {app_id} 不存在")
        
        if not os.path.exists(config_path):
            return error(400, "配置文件不存在")

        # 读取现有配置
        with open(config_path, "r", encoding="utf-8") as f:
            config_data = json.load(f)
        # # 将工作流file_path文件移到app_dir文件夹下
        # workflowId = config_data['workflowId']
        # comfyPath = Path(os.path.join(app_dir, "comfy.json"))
        # if comfyPath.exists:
        #     workflowAPI = getWorkflowAPIJSONById(workflowId)
        #     comfyPath.write_text(json.dumps(workflowAPI))
        
        # 更新配置数据（保留 createTime）
        create_time = config_data.get("createTime", datetime.now().isoformat())

        config_data.update({
            "name": data.get("name", config_data.get("name")),
            "description": data.get("description", config_data.get("description", "")),
            "icon": data.get("icon", config_data.get("icon", "")),
            "inputs": data.get("inputs", config_data.get("inputs", [])),
            "createTime": create_time,
            "updateTime": datetime.now().isoformat()
        })

        # 保存更新后的配置
        with open(config_path, "w", encoding="utf-8") as f:
            json.dump(config_data, f, ensure_ascii=False, indent=2)

        return success({
            "message": "应用更新成功"
        })

    except json.JSONDecodeError:
        return error(400, "无效的JSON格式")
    except Exception as e:
        return error(400, f"更新应用失败: {str(e)}")

# ============ 删除应用 ============


@router.post("/app/delete")
async def delete_app(request):
    """
    删除应用
    POST /easycomfyui/api/app/delete

    request:
    {
        "appId": "应用ID"
    }

    Returns:
        {
            "message": ""
        }
    """
    try:
        # 获取请求参数
        data = await request.json()
        app_id = data.get("appId")
        
        if not app_id:
            return error(errorMessage="appId is required")
        
        # 根据appId构建文件夹路径
        app_dir = os.path.join(APP_DATA_DIR, app_id)
        
        # 检查文件夹是否存在
        if not os.path.exists(app_dir):
            return error(errorMessage=f"App directory not found for appId: {app_id}")
        
        # 检查是否是目录
        if not os.path.isdir(app_dir):
            return error(errorMessage=f"Path is not a directory: {app_id}")
        
        # 删除整个应用文件夹
        import shutil
        shutil.rmtree(app_dir)
        
        return success({"message": f"App {app_id} deleted successfully"})
        
    except Exception as e:
        return error(errorMessage=f"Failed to delete app: {str(e)}")

@router.get('/version')
def appVersion(request):
    return success(APP_VERSION)