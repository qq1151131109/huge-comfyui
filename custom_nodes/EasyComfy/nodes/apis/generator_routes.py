"""
生成产物接口路由
支持ComfyUI工作流生成和历史管理
"""

import json
import asyncio
from aiohttp_sse import EventSourceResponse

from ..utils import APP_DATA_DIR, logger, validate_workflow
from ..response import success, error
from ..route_decorator import router
from .task_manager import task_pollers, sse_clients, TaskPoller


class SetEncoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, set):
            return list(obj)
        return super().default(obj)

# ============ 生成产物 ============

@router.post("/generator")
async def generator(request):
    """
    生成产物
    GET /easycomfyui/api/generator?id=应用ID&inputs={"comfyId-classType-attributeName":"value_1"}

    URL参数:
    - id: 应用ID
    - inputs: JSON格式的输入参数字符串
    - 其他参数: 客户端传递的额外参数

    第一步：通过id从WORKFLOW_DIR / {id} / comfy.json 读取工作流
    第二步：将inputs中的值赋值给工作流
    第三步：将工作流通过ComfyUI api提交成任务
    第四步：等待任务完成，通过SSE将消息推送前端
    第五步：任务完成，将结果保存成历史，保存到WORKFLOW_DIR / {id} / history.json中
    """
    try:
        # 从URL参数解析请求数据
        data = await request.json() if request.body_exists else {}
        app_id = data.get("id")
        # client_id = query.get('client_id')
        # if client_id is None:
        #     client_id = str(uuid.uuid4())
        inputs_str = data.get("inputs", "{}")
        # try:
            # number = int(data.get("number", 1))
        # except:
        number = 1
        # 解析inputs JSON字符串
        try:
            inputs = inputs_str;# json.loads(inputs_str) if inputs_str else {}
        except json.JSONDecodeError as e:
            return error(400, f"inputs参数格式错误: {str(e)}")

        if not app_id:
            return error(400, "应用ID不能为空")

        # if app_id in task_pollers:
        #     return error(400, f"应用{app_id}正在生成，请稍后重试")

        # 第一步：读取工作流文件
        workflow_file = APP_DATA_DIR / app_id / "comfy.json"

        if not workflow_file.exists():
            return error(400, f"工作流文件不存在: {workflow_file}")

        try:
            with open(workflow_file, 'r', encoding='utf-8') as f:
                workflow = json.load(f)
        except json.JSONDecodeError as e:
            return error(400, f"工作流文件格式错误: {e}")
        # 创建并启动任务轮询器
        poller = task_pollers.get(app_id, TaskPoller(app_id))
        # 第三步：提交工作流到ComfyUI
        try:
            prompt_ids = await poller.submit_workflow_to_comfyui(number, workflow, inputs=inputs)
        except Exception as e:
            return error(400, json.dumps(e.args[0]), errorCode='invalid_workflow')

        # appTaskManager[app_id] = prompt_ids
        return success({"result": prompt_ids})
    except Exception as e:
        logger.error(f"Generator error: {e}")
        return error(500, f"生成失败: {str(e)}")
        
@router.get("/generator/sse")
async def generator_sse(request):
    query = request.rel_url.query
    app_id = query.get("id")
    if not app_id:
        return error(400, 'id is requirement')

    try:
        async def event_publisher(response):
            while True:
                # 检查连接状态，如果断开则退出
                if not response.is_connected():
                    break
                yield {
                    'event': 'ping',
                }
                await asyncio.sleep(30)

        # 创建并返回SSE响应
        resp = EventSourceResponse(headers={
            'Access-Control-Allow-Origin': '*',
            'Access-Control-Allow-Methods': 'GET, POST, OPTIONS',
            'Access-Control-Allow-Headers': 'Content-Type',
        })

        await resp.prepare(request)
        await resp.send(
            data='connected',
            event='connected'
        )
        sse_clients.setdefault(app_id, []).append(resp)
        logger.info(f'{app_id} SSE连接成功')

        try:
             async for event in event_publisher(resp):
                if resp.is_connected():
                    try:
                        await resp.send(
                            data=event.get('data', ''),
                            event=event.get('event', '')
                        )
                    except Exception as e:
                        # 失败打印日志
                        logger.info(f"SSE发送事件失败: {e}")
                        break
                else:
                    break
        except Exception as e:
            logger.info(f"error: {e}")
        finally:
            logger.info(f"{app_id} SSE断开连接，数据已清理")
            resp.stop_streaming()
            sse_clients.get(app_id, []).remove(resp)
            if len(sse_clients.get(app_id, [])) == 0:
                del sse_clients[app_id]

        return resp

    except Exception as e:
        logger.error(f"Generator error: {e}")
        return error(400, f"连接失败: {str(e)}")
    

# ============ 产物历史 ============


@router.post("/generator/history")
async def generator_history(request):
    """
    获取产物历史
    POST /easycomfyui/api/generator/history

    request:
    {
        "appId": ""
    }

    Returns:
        [
            {
                "id": "" ,
                "url": "产物相对地址"
            }
        ]

    """
    try:
        # 解析请求数据
        data = await request.json() if request.body_exists else {}
        app_id = data.get("appId")

        if not app_id:
            return error(400, "应用ID不能为空")

        # 读取历史文件
        app_dir = APP_DATA_DIR / app_id
        history_file = app_dir / "history.json"

        if not history_file.exists():
            # 如果历史文件不存在，返回空列表
            return success([])

        try:
            with open(history_file, 'r', encoding='utf-8') as f:
                history_data = json.load(f)
        except json.JSONDecodeError as e:
            logger.error(f"Error reading history file: {e}")
            return error(400, "历史文件格式错误")

        # 提取产物信息
        result = []
        for entry in history_data:
            prompt_id = entry.get("id")
            result_data = entry.get("result", {})

            # 从ComfyUI历史结果中提取图片路径
            outputs = result_data.get("outputs", {})

            for node_output in outputs:
                output_item = {
                    **node_output,
                    'promptId': prompt_id,
                    'timestamp': entry.get("timestamp")
                }
                result.append(output_item)
        # 按时间戳降序排列（最新的在前面）
        result.sort(key=lambda x: x.get("timestamp", ""), reverse=True)

        return success(result)

    except json.JSONDecodeError:
        return error(400, "请求数据格式错误")
    except Exception as e:
        logger.error(f"Generator history error: {e}")
        return error(400, f"获取历史失败: {str(e)}")

# ============ 产物删除 ============


@router.post("/generator/delete")
async def generator_delete(request):
    """
    删除产物
    POST /easycomfyui/api/generator/delete

    request:
    {
        "id": "产物ID (prompt_id 或 prompt_id_index)"
    }

    Returns:
        {
            "message": "删除成功"
        }
    """
    try:
        # 解析请求数据
        data = await request.json()
        delete_id = data.get("promptId")
        filename = data.get('filename')

        if not delete_id or not filename:
            return error(400, "promptId或者filename不能为空")

        # 需要通过所有应用搜索这个产物
        # 因为请求只提供了产物ID，没有提供应用ID

        for app_dir in APP_DATA_DIR.iterdir():
            if not app_dir.is_dir():
                continue

            history_file = app_dir / "history.json"
            if not history_file.exists():
                continue

            try:
                with open(history_file, 'r', encoding='utf-8') as f:
                    history_data = json.load(f)
            except (json.JSONDecodeError, Exception):
                continue

            # 检查这个应用中是否有对应的产物
            updated_history = []
            deleted = False

            for entry in history_data:
                prompt_id = entry.get("id")

                # 检查是否匹配（支持 prompt_id 和 prompt_id_index 格式）
                if delete_id == prompt_id:
                    # 找到匹配的prompt_id，从outputs中删除指定filename的项
                    outputs = entry.get('result', {}).get('outputs', [])

                    # 使用列表推导式删除匹配filename的项
                    updated_outputs = [output for output in outputs if output.get('filename') != filename]

                    # 如果删除了某些项，更新entry
                    if len(updated_outputs) < len(outputs):
                        entry['result']['outputs'] = updated_outputs
                        deleted = True

                    # 如果outputs为空，可以选择删除整个entry或保留空entry
                    if updated_outputs:
                        updated_history.append(entry)  # 保留有剩余outputs的entry
                    else:
                        # outputs为空，删除整个entry
                        deleted = True
                else:
                    updated_history.append(entry)

            # 如果在这个应用中找到并删除了产物，更新历史文件
            if deleted:
                try:
                    with open(history_file, 'w', encoding='utf-8') as f:
                        json.dump(updated_history, f, ensure_ascii=False, indent=2)
                    logger.info(f"Deleted generation history entry {delete_id} from {app_dir.name}")
                    return success({"message": "删除成功"})
                except Exception as e:
                    logger.error(f"Error updating history file: {e}")
                    return error(400, "更新历史文件失败")
        return error(400, f"未找到产物ID: {delete_id}")

        

    except json.JSONDecodeError:
        return error(400, "请求数据格式错误")
    except Exception as e:
        logger.error(f"Generator delete error: {e}")
        return error(400, f"删除失败: {str(e)}")
