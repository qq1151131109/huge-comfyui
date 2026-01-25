import json
import os
from pathlib import Path
import logging
import folder_paths
from .workflow_converter import workflow_to_api
from server import PromptServer
import nodes

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)
DATA_DIR = Path(folder_paths.get_user_directory()) / "EasyComfy"
APP_DATA_DIR = DATA_DIR / 'apps'

# 从 pyproject.toml 读取版本号
def _get_version() -> str:
    try:
        pyproject_path = Path(__file__).parent.parent / "pyproject.toml"
        if pyproject_path.exists():
            with open(pyproject_path, 'r', encoding='utf-8') as f:
                for line in f:
                    line = line.strip()
                    if line.startswith('version'):
                        # 解析 version = "x.x.x" 格式
                        version = line.split('=')[1].strip().strip('"').strip("'")
                        return version
    except Exception as e:
        logger.warning(f"Failed to read version from pyproject.toml: {e}")
    return "1.0.0"

APP_VERSION = _get_version()
API_PREFIX = "/easycomfy/api"
APP_NAME = "EasyComfy"
FLOWMSG = f"\033[38;5;129m{APP_NAME} - {APP_VERSION}\033[0m"
WORKFLOW = 'workflow'
WORKFLOW_DIR = DATA_DIR / WORKFLOW 

def ensure_data_folders():
    try:
        DATA_DIR.mkdir(parents=True, exist_ok=True)
    except Exception as e:
        logger.error(f"{__name__}: Could not create data dirs: {e}")


# 安全的从json里取数据
def safe_get_json(data: dict, key: str, default=None):
    """安全地从JSON数据中获取值"""
    return data.get(key, default)

def validate_workflow(data: dict) -> tuple[bool, str]:
    """
    验证 ComfyUI API 格式的 JSON
    返回: (是否有效, 错误信息)
    """
    if not isinstance(data, dict):
        return False, "根节点必须是字典"
    
    if not data:
        return False, "数据不能为空"
    
    for node_id, node in data.items():
        # 验证 node_id 是数字字符串
        if not node_id.isdigit():
            return False, f"节点ID必须是数字字符串: {node_id}"
        
        # 验证 node 是字典
        if not isinstance(node, dict):
            return False, f"节点 {node_id} 必须是字典"
        
        # 验证必需字段
        if "inputs" not in node:
            return False, f"节点 {node_id} 缺少 inputs 字段"
        
        if "class_type" not in node:
            return False, f"节点 {node_id} 缺少 class_type 字段"
        
        # 验证 inputs
        inputs = node["inputs"]
        if not isinstance(inputs, dict):
            return False, f"节点 {node_id} 的 inputs 必须是字典"
        
        # 验证 inputs 中的值
        for key, value in inputs.items():
            if not validate_input_value(value):
                return False, f"节点 {node_id} 的 inputs.{key} 值类型无效"
        
        # 验证 class_type
        if not isinstance(node["class_type"], str):
            return False, f"节点 {node_id} 的 class_type 必须是字符串"
    
    return True, "验证通过"

def validate_input_value(value) -> bool:
    """验证 input 值的类型"""
    # 基础类型
    if isinstance(value, (int, float, str, bool)):
        return True
    
    # 连接引用: ["node_id", slot_index]
    if isinstance(value, list):
        if len(value) == 2:
            if isinstance(value[0], str) and isinstance(value[1], int):
                return True
        return False
    
    return False

# 通过选择workflow获取API JSON
def getWorkflowAPIJSONByWorkflow(request, workflowId: str):
    """
    将普通 ComfyUI 工作流 JSON 转换为 API 格式 JSON
    """
    sever = PromptServer.instance
    path = sever.user_manager.get_request_user_filepath(request, 'workflows')
    workflow_path = Path(os.path.join(path, workflowId))
    if not workflow_path.exists():
        return None
    workflow = json.loads(workflow_path.read_text(encoding='utf-8'))
    return workflow_to_api(workflow, nodes.NODE_CLASS_MAPPINGS)

# 通过上传的API json获取
def getWorkflowAPIJSONById(workflowId: str):
    file_path = WORKFLOW_DIR / workflowId
    # 检查文件是否存在
    if not file_path.exists():
        raise ValueError('工作流文件不存在')
    workflowContent = file_path.read_text(encoding='utf-8')
    workflowJson = json.loads(workflowContent)
    return workflowJson

# 通过AppID 获取 APIJSON
def getWorkflowAPIJSONByAppID(appId: str):
    file_path = APP_DATA_DIR / appId / 'comfy.json'
    # 检查文件是否存在
    if not file_path.exists():
        raise ValueError('工作流文件不存在')
    workflowContent = file_path.read_text(encoding='utf-8')
    workflowJson = json.loads(workflowContent)
    return workflowJson