"""
图片接口路由
支持图片上传和显示功能
"""

from asyncio.log import logger
import json
import os
from pathlib import Path
from datetime import datetime
import uuid
from aiohttp import web
import nodes

from ..apis.file_routes import WORKFLOW_DIR
from ..response import error, success
from server import PromptServer

from ..utils import APP_DATA_DIR, getWorkflowAPIJSONByAppID, getWorkflowAPIJSONById, getWorkflowAPIJSONByWorkflow, safe_get_json
from ..route_decorator import router


def exchangeType(input):
    if len(input) > 1:
        extra = input[1]
        if extra is not None:
            if 'image_upload' in extra:
                return 'imageUpload'
            elif 'video_upload' in extra:
                return 'videoUpload'
            elif 'audio_upload' in extra:
                return 'audioUpload'
            elif 'file_upload' in extra:
                return 'fileUpload'
    type = input[0]
    """转换类型字符串为对应的枚举值"""
    if isinstance(type, list):
        return 'enum'
    type_mappings = {
        "FLOAT": "float",
        "INT": "int",
        "STRING": "string",
        "BOOLEAN": "boolean",
        "MODEL": "model",
        "IMAGE": "image"
    }
    return type_mappings.get(type.upper(), None)

# ============ 节点列表 ============
@router.post("/node/list")
async def node_list(request: web.Request):
    """
    节点列表
    POST /easycomfyui/api/node/list

    实现逻辑：
    第一步：comfy.json => [{class_type_1},{class_type_2}]
    第二步：请求/object_info/{class_type_1}
    第三步：获取var object = input.required.{property_name}
    第四步：object[0] == 'FLOAT'/'INT'/Object/.... 支持类型持续迭代

    request:
    {
        "page": "" ,
        "workflowId": "",
        "keywords": "",
        "property": [],
        "node":[]
    }
    Returns:
        {
        "status": "success",
            "results": [
                {
            "name": "{_meta_title}_{property_name}" ,
                    "comfyId": "{comfyId}",
                    "defaultValue": "",
                    "id": "{easyId}",
                    "type":input.required.{property_name}[0] != "array"? input.required.{property_name}[0]:"enum",
                    "enum": input.required.{property_name}[0],
                    "desc": input.required.{property_name}[1]
                }
            ],
            "total": 100,
            "page": 1,
            "pageSize": 20,
        }
    """
    json_data =  await request.json()
    workflows = safe_get_json(json_data, "workflows")
    appId = safe_get_json(json_data, "appId")
    if workflows is None and appId is None:
        return error(400, errorMessage="workflowId and appId is required")
    keywords = safe_get_json(json_data, "keywords")
    property = safe_get_json(json_data, "property")
    node = safe_get_json(json_data, "node")
    page = int(safe_get_json(json_data, "page", 1))
    try:
        # workflowJson = getWorkflowAPIJSONByWorkflow(request, workflowId)
        if appId is not None:
            # logger.info('原工作流已被删除，使用应用工作流')
            workflowJson = getWorkflowAPIJSONByAppID(appId)
        else:
            workflowJson = workflows
        # if workflowId is not None:
        # else:
        #     workflowJson = getWorkflowAPIJSONByAppID(appId)
    except Exception as e:
    # 检查文件是否存在
        return error(400, errorMessage=e.args[0])
    # workflowContent = file_path.read_text(encoding='utf-8')
    # workflowJson = json.loads(workflowContent)
    result = []
    for key, node in workflowJson.items():
        node_class = node.get("class_type", '')
        if (node_class is not None) and (node_class in nodes.NODE_CLASS_MAPPINGS):
            obj_class = nodes.NODE_CLASS_MAPPINGS[node_class]
            input_types = obj_class.INPUT_TYPES()
            allInputs = input_types.get('required')
            for attributeKey,input in allInputs.items():
                if len(input) > 0:
                    type = exchangeType(input)
                    defaultValue = node.get("inputs", {}).get(attributeKey, None)
                    if type is not None and not isinstance(defaultValue, list):
                        out = {}
                        # out['id'] = uuid.uuid4().hex
                        out['type'] = type
                        out['classType'] = node_class
                        out['attributeName'] = attributeKey
                        out['comfyId'] = key
                        if(type == 'enum'):
                            out['enums'] = input[0]
                        if len(input) > 1:
                            out['desc'] = input[1]
                        out['defaultValue'] = defaultValue
                        # print(json.dumps(obj_class.__dict__))
                        result.append(out)
    return success(result)


# ============ 节点详情 ============
@router.post("/node/detail")
async def node_info(request):
    """
    节点属性的枚举值
    POST /easycomfyui/api/node/detail

    request:
    {
        "id": "{easyId}"
    }

    Returns:
        {
            "status": "success"

        }
    """
    pass

# ============ 获取workflow列表 ============
@router.post("/node/workflow/list")
async def node_workflow_list(request):
    """
    获取workflow列表
    POST /easycomfyui/api/node/workflow/list

    request:
    {
        "page": "" ,
        "keywords": ""
    }

    Returns:
        {
            "status": "success",
            "results": [
                {
                    "id": "workflow id",
                    "name": "workflow name",
                    "description": "workflow description",
                    "nodes": [
                        {
                            "id": "node id",
                            "type": "node type",
                            ...
                        }
                    ]
                    }
                    """
    server = PromptServer.instance
    path = server.user_manager.get_request_user_filepath(request, 'workflows')
    if not path:
        return error(403, errorMessage="Invalid directory")
    if not os.path.exists(path):
        return error(404, errorMessage="Directory not found")

    # 使用 pathlib 递归查找所有 workflow 文件（.json 格式）
    path_obj = Path(path)
    def get_file_info(file_path: Path):
        stat = file_path.stat()
        return server.user_manager.get_file_info(file_path, path)
    workflowPaths = [
        get_file_info(file_path)
        for file_path in path_obj.rglob('*.json')
        if file_path.is_file()
    ]
    return success(workflowPaths)
