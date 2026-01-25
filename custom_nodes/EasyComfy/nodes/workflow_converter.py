"""
工作流格式转换工具
将普通 ComfyUI 工作流 JSON 转换为 API 格式 JSON
"""
import json
from typing import Dict, Any, List, Optional



def workflow_to_api(
    workflow: Dict[str, Any],
    node_defs: Dict[str, Any]
) -> Dict[str, Any]:
    """
    将普通 ComfyUI 工作流 JSON 转换为 API 格式 JSON
    
    Args:
        workflow: 普通工作流 JSON 对象
        node_defs: 节点定义字典，从 /object_info 获取，格式为 {class_type: node_info}
                   必须提供以确保正确的参数名称映射
    
    Returns:
        API 格式的 JSON 对象，结构为 {node_id: {class_type: str, inputs: dict}}
    
    Examples:
        >>> api_wf = workflow_to_api(workflow, node_defs)
    """
    # 如果已经是 API 格式，直接返回
    if _is_api_format(workflow):
        return workflow
    
    api_workflow = {}
    nodes = workflow.get("nodes", [])
    links = workflow.get("links", [])
    
    # 构建连线映射
    link_map = _build_link_map(links)
    
    for node in nodes:
        node_id = str(node.get("id"))
        node_type = node.get("type")
        
        if not node_type:
            continue
        
        inputs = {}
        
        node_def = node_defs.get(node_type)
        if not node_def:
            # 有些节点是辅助节点，不参与转换
            continue
        input_def = node_def.INPUT_TYPES()
        
        # 映射 widgets 到输入名称
        widgets_values = node.get("widgets_values", [])
        required_inputs = input_def.get("required", {})
        optional_inputs = input_def.get("optional", {})
        
        # 按顺序映射 widget 值到输入字段
        widget_index = 0
        for input_name, input_spec in {**required_inputs, **optional_inputs}.items():
            # 检查这个输入是否来自连线
            input_slot = _find_input_slot(node, input_name)
            if input_slot is not None and node_id in link_map and input_slot in link_map[node_id]:
                # 这是一个连线输入
                source_node_id, source_slot = link_map[node_id][input_slot]
                inputs[input_name] = [str(source_node_id), source_slot]
                # 基本类型即使有连线，也会占用widgets_values的默认值
                if is_widget_type(input_spec[0]):
                    widget_index += 1
            else:
                if isinstance(widgets_values, dict):
                    inputs[input_name] = widgets_values[input_name]
                elif isinstance(widgets_values, list):
                    # 这是一个 widget 输入
                    if widget_index < len(widgets_values):
                        inputs[input_name] = widgets_values[widget_index]
                        widget_index += 1
                    # 参考ComfyUI_frontend/src/renderer/extensions/vueNodes/widgets/composables/useIntWidget.ts:70 controlAfterGenerate
                    controlAfterGenerate = len(input_spec) > 1 and (input_spec[1].get('control_after_generate') or (input_spec[1].get('name') in ['seed', 'noise_seed']))
                    if controlAfterGenerate:
                        widget_index += 1
        
        # 构建节点对象
        node_obj = {
            "inputs": inputs,
            "class_type": node_type,
        }
        
        # 添加 _meta 字段（如果节点有标题）
        if "title" in node:
            node_obj["_meta"] = {"title": node["title"]}
        
        api_workflow[node_id] = node_obj
    
    return api_workflow


def _is_api_format(workflow: Dict[str, Any]) -> bool:
    """
    判断是否已经是 API 格式
    API 格式的特征：
    - 顶层键都是数字字符串（节点 ID）
    - 每个值都包含 class_type 和 inputs
    """
    if not workflow:
        return False
    
    # 检查是否有 nodes 或 links 键（普通格式特征）
    if "nodes" in workflow or "links" in workflow:
        return False
    
    # 检查顶层键是否都符合 API 格式
    for key, value in workflow.items():
        if not isinstance(value, dict):
            return False
        if "class_type" not in value:
            return False
        # 不强制要求 inputs，因为某些节点可能没有输入
    
    return True


def _build_link_map(links: List) -> Dict[str, Dict[int, tuple]]:
    """
    构建连线映射
    
    Args:
        links: 连线列表，格式为 [[link_id, source_node_id, source_slot, target_node_id, target_slot, type], ...]
    
    Returns:
        {目标节点ID: {输入槽位: (源节点ID, 输出槽位)}}
    """
    link_map = {}
    for link in links:
        if len(link) < 5:
            continue
        
        # link 格式：[link_id, source_node_id, source_slot, target_node_id, target_slot, ...]
        source_node_id = link[1]
        source_slot = link[2]
        target_node_id = str(link[3])
        target_slot = link[4]
        
        if target_node_id not in link_map:
            link_map[target_node_id] = {}
        
        link_map[target_node_id][target_slot] = (source_node_id, source_slot)
    
    return link_map


def _find_input_slot(node: Dict, input_name: str) -> Optional[int]:
    """
    查找输入名称对应的槽位索引
    这需要根据节点定义和前端结构推断
    """
    # 这是一个简化实现，实际情况可能更复杂
    # 通常需要解析节点的 inputs 数组
    node_inputs = node.get("inputs", [])
    for i, inp in enumerate(node_inputs):
        if isinstance(inp, dict) and inp.get("name") == input_name:
            return i
    return None


# CLI 工具函数
# def convert_file(input_path: str, output_path: str, node_defs_path: str):
#     """
#     从文件转换工作流格式
    
#     Args:
#         input_path: 输入的普通工作流 JSON 文件路径
#         output_path: 输出的 API 工作流 JSON 文件路径
#         node_defs_path: 节点定义 JSON 文件路径（从 /object_info 下载，必需）
#     """
#     with open(input_path, 'r', encoding='utf-8') as f:
#         workflow = json.load(f)
    
#     with open(node_defs_path, 'r', encoding='utf-8') as f:
#         node_defs = json.load(f)
    
#     # 使用 workflow_to_api 进行转换
#     api_workflow = workflow_to_api(workflow, node_defs)
    
#     with open(output_path, 'w', encoding='utf-8') as f:
#         json.dump(api_workflow, f, indent=2, ensure_ascii=False)
    
#     print(f"转换完成: {input_path} -> {output_path}")


# if __name__ == "__main__":
#     import sys
    
    # if len(sys.argv) < 4:
    #     print("用法: python workflow_converter.py <输入文件> <输出文件> <节点定义文件>")
    #     print("\n示例:")
    #     print("  python workflow_converter.py workflow.json workflow_api.json object_info.json")
    #     print("\n说明:")
    #     print("  - 必须提供节点定义文件(object_info.json)以确保正确的参数名称映射")
    #     print("  - 可通过访问 ComfyUI 的 /object_info 接口获取节点定义")
    #     sys.exit(1)
    
    # input_file = sys.argv[1]
    # output_file = sys.argv[2]
    # node_defs_file = sys.argv[3]
    
#     convert_file(input_file, output_file, node_defs_file)
def is_widget_type(type_info):
    """
    判断参数是否是 widget 类型
    
    Args:
        type_info: 可能是字符串 "INT" 或 列表 ["option1", "option2"]
    """
    
    # 1. 基础类型
    PRIMITIVE_TYPES = {"INT", "FLOAT", "STRING", "BOOLEAN", "BOOL"}
    
    if isinstance(type_info, str):
        # 基础类型是 widget
        if type_info in PRIMITIVE_TYPES:
            return True
        # 其他字符串类型（如 "IMAGE", "CONDITIONING"）不是 widget
        return False
    
    # 2. 列表/元组 = combo 下拉框（也是 widget）
    if isinstance(type_info, (list, tuple)):
        # 检查是否是选项列表 ["opt1", "opt2", ...]
        if len(type_info) > 0 and all(isinstance(x, str) for x in type_info):
            return True
    
    return False
