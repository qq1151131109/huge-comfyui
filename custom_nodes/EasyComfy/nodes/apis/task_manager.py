import asyncio
from datetime import datetime
import random
import json
import uuid
from ..utils import APP_DATA_DIR, logger, DATA_DIR
import time
from server import PromptServer
from comfy_execution.progress import NodeState, get_progress_state
from aiohttp_sse import EventSourceResponse

import execution


# APP与任务对应关系
# appTaskManager = {}
# def hasTask(appId):
#     return appId not in appTaskManager.keys() or len(appTaskManager.get(appId)) > 0

class DataEvent:
    def __init__(self, event: str, data: dict):
        self.event = event
        self.data = data

# 任务轮询管理器
class TaskPoller:
    def __init__(self, app_id: str):
        self.app_id = app_id
        self.prompt_ids = []
        self.running_prompt_id = None
        self.elapsed_time = 0
        self.is_finished = False
        self.poll_interval = 2
        self.start_time = time.time()

    async def _start_polling(self):
        """开始轮询任务状态"""
        asyncio.create_task(self._poll_loop())

    async def _poll_loop(self):
        """轮询循环"""
        while not self.is_finished:
            try:
                self.elapsed_time = int(time.time() - self.start_time)
                await self._update_status()

                # 检查是否所有任务完成
                if len(self.prompt_ids) == 0:
                    self.is_finished = True
                    # 从管理器中移除
                    if self.app_id in task_pollers:
                        del task_pollers[self.app_id]
                    break

                await asyncio.sleep(self.poll_interval)

            except Exception as e:
                logger.error(f"Task polling error for app {self.app_id}: {e}")
                await asyncio.sleep(self.poll_interval)

    async def _sendEvent(self, event: DataEvent):
        """直接发送SSE事件到所有连接的客户端"""
        sseList: list[EventSourceResponse] = sse_clients.get(self.app_id, [])
        for resp in sseList:
            if resp.is_connected():
                try:
                    await resp.send(
                        data=json.dumps(event.data),
                        event=event.event
                    )
                except Exception as e:
                    logger.error(f'SSE send error: {e}')

    # ============ 配置和工具函数 ============
    def parse_input_key(self, key: str) -> tuple[str, str, str]:
        """
        解析输入键格式: comfyId-classType-attributeName
        返回: (comfyId, classType, attributeName)
        """
        parts = key.split('.', 2)
        if len(parts) == 3:
            return parts[0], parts[1], parts[2]
        else:
            raise ValueError(f"Invalid input key format: {key}. Expected: comfyId-classType-attributeName")

    def apply_inputs_to_workflow(self, workflow: dict, inputs: dict) -> dict:
        """
        将输入值应用到工作流
        """
        modified_workflow = workflow.copy()

        # 预先随机，然后前端再替换
        for comfy_id, node in modified_workflow.items():
            keys_to_check = ['seed', 'noise_seed']
            if any(item in node["inputs"] for item in keys_to_check):
                # 获取所有匹配的 key
                matched_keys = [key for key in keys_to_check if key in node["inputs"]]
                # 遍历处理
                for key in matched_keys:
                    print(f"{key}: {node['inputs'][key]}")
                    value = random.randint(0, 2**64 - 1)
                    node["inputs"][key] = value
                    logger.info(f"Pre-Applied  {comfy_id}.{node['class_type']}.{key}={value} to workflow")


        for key, value in inputs.items():
            try:
                comfy_id, class_type, attribute_name = self.parse_input_key(key)

                # 检查节点是否存在
                if comfy_id not in modified_workflow:
                    logger.warning(f"Node {comfy_id} not found in workflow")
                    continue

                # 验证 class_type 是否匹配
                if modified_workflow[comfy_id].get("class_type") != class_type:
                    logger.warning(f"Class type mismatch for node {comfy_id}: expected {class_type}, got {modified_workflow[comfy_id].get('class_type')}")
                    continue

                # 应用值到节点的输入
                if "inputs" not in modified_workflow[comfy_id]:
                    modified_workflow[comfy_id]["inputs"] = {}
                
                modified_workflow[comfy_id]["inputs"][attribute_name] = value
                logger.info(f"Auto Applied {key}={value} to workflow")
            except ValueError as e:
                logger.error(f"Error parsing input key {key}: {e}")
                continue

        logger.info(f"workflow modify: {json.dumps(modified_workflow)}")
    
        return modified_workflow

    async def submit_workflow_to_comfyui(self, count: int, workflow: dict, inputs: dict = None) -> str:
        """
        直接调用ComfyUI API提交工作流
        返回 prompt_id
        """
        
        # 准备执行数据
        extra_data = {
            "client_id": str(uuid.uuid4()),
            "create_time": int(time.time() * 1000)  # timestamp in milliseconds
        }
        
        prompt_ids = []
        for i in range(count):
            # 第二步：应用输入值到工作流
            workflow = self.apply_inputs_to_workflow(workflow, inputs)
            
            sensitive = {}

            # 处理敏感数据
            for sensitive_val in execution.SENSITIVE_EXTRA_DATA_KEYS:
                if sensitive_val in extra_data:
                    sensitive[sensitive_val] = extra_data.pop(sensitive_val)
            # 生成prompt_id
            prompt_id = str(uuid.uuid4())
            prompt_ids.append(prompt_id)
            logger.info(f"id: {prompt_id} workflow: {json.dumps(workflow)}")

            # 获取PromptServer实例
            server = PromptServer.instance
            if server is None:
                raise Exception("PromptServer instance not available")

            # 验证工作流
            valid = await execution.validate_prompt(prompt_id, workflow, None)

            if not valid[0]:
                logger.error(valid)
                raise Exception({'error':valid[1], 'node_errors': valid[3]})
            outputs_to_execute = valid[2]
            # 获取任务编号
            number = server.number
            server.number += 1

            # 直接调用prompt_queue.put提交任务
            server.prompt_queue.put((number, prompt_id, workflow, extra_data, outputs_to_execute, sensitive))
            await asyncio.sleep(1)
        self.prompt_ids.extend(prompt_ids)
        if not task_pollers.get(self.app_id):
            task_pollers[self.app_id] = self
        await self._start_polling()
        return prompt_ids

    
    def get_queue_status(self):
        """直接获取队列状态"""
        server = PromptServer.instance
        if server is None:
            return None

        current_queue = server.prompt_queue.get_current_queue_volatile()
        remove_sensitive = lambda queue: [x[:5] for x in queue]  # 只保留前5个元素，移除敏感信息
        queue_running = remove_sensitive(current_queue[0])
        queue_pending = remove_sensitive(current_queue[1])
        return {
            'queue_running': [item[1] for item in queue_running],
            'queue_pending': [item[1] for item in queue_pending]
        }

    async def _update_status(self):
        """更新任务状态"""
        if self.running_prompt_id and self.running_prompt_id in self.prompt_ids:
            # 更新正在运行的任务
            status = self._check_single_task_status(self.running_prompt_id)
            if status:
                # 直接发送事件
                await self._sendEvent(DataEvent(status['event'], status['data']))

                # 如果任务完成或出错，从列表中移除
                if status.get('event') in ['complete', 'sseError']:
                    if self.running_prompt_id in self.prompt_ids:
                        self.prompt_ids.remove(self.running_prompt_id)
                    self.running_prompt_id = None
        else:
            # 检查是否有新任务开始运行
            if len(self.prompt_ids) > 0:
                queue_status = self.get_queue_status()
                if queue_status:
                    queue_running = queue_status.get('queue_running', [])
                    queue_pending = queue_status.get('queue_pending', [])

                    # 查找正在运行的任务
                    running_task = next((pid for pid in self.prompt_ids if pid in queue_running), None)
                    if running_task:
                        self.running_prompt_id = running_task
                        # 发送开始事件
                        await self._sendEvent(DataEvent(
                            'start',
                            {
                                'promptId': running_task,
                                'status': 'submitted'
                            }
                        ))
                    else:
                        # 检查是否在队列中
                        all_in_queue = set(self.prompt_ids).issubset(queue_pending)
                        if all_in_queue:
                            # 发送队列事件
                            await self._sendEvent(DataEvent(
                                'queue',
                                {
                                    'status': 'pending',
                                    'elapsed_time': self.elapsed_time,
                                    'queue_position': next((i for i, item in enumerate(queue_pending) if item in self.prompt_ids), 0)
                                }
                            ))
                        else:
                            # 检查历史中是否有完成的任务
                            for prompt_id in self.prompt_ids.copy():
                                result_data = self.get_history(prompt_id)
                                if result_data is not None:
                                    # 保存历史
                                    self.save_generation_history(self.app_id, prompt_id, result_data)
                                    # 发送完成事件
                                    await self._sendEvent(DataEvent(
                                        'complete',
                                        {
                                            'status': 'completed',
                                            'promptId': prompt_id,
                                            'result': result_data,
                                            'isFinished': len(self.prompt_ids) == 1
                                        }
                                    ))
                                    self.prompt_ids.remove(prompt_id)
                                else:
                                    # 任务可能被终止
                                    # 发送错误事件
                                    await self._sendEvent(DataEvent(
                                        'sseError',
                                        {
                                            'promptId': prompt_id,
                                            'errorCode': 'interrupt',
                                            'errorMessage': f'任务{prompt_id}异常终止'
                                        }
                                    ))
                                    self.prompt_ids.remove(prompt_id)

    def get_progress(self, prompt_id: str):
        state = get_progress_state()
        prompt = state.dynprompt.get_original_prompt()
        if state.prompt_id == prompt_id:
            for node_id, node_data in state.nodes.items():
                if node_data.get('state') == NodeState.Running and node_id in prompt:
                    return {
                        'value': node_data.get('value', 0),
                        'max': node_data.get('max', 1),
                        'nodeId': node_id,
                        'nodeName': prompt[node_id].get('class_type'),
                        'state': node_data.get('state').value
                    }
        return None
    def get_history(self, prompt_id: str = None):
      """直接获取任务历史"""
      server = PromptServer.instance
      if server is None:
          return None

      history = server.prompt_queue.get_history(prompt_id)
      if not history:
          return None
      result = {}
      try:
          result['prompt'] = history[prompt_id]['prompt']
          outputs = history[prompt_id]['outputs']
          if not outputs:
              return None

          # 解析outputs，转换为统一格式的对象数组
          parsed_outputs = []
          for node_id, node_outputs in outputs.items():
              for output_type, output_list in node_outputs.items():
                  for output_item in output_list:
                      if isinstance(output_item, dict):
                          type = output_type
                          if type == 'images' and output_item.get("filename", "").endswith('.mp4'):
                              type = 'video'
                          parsed_outputs.append({
                              "outputType": type,
                              "type": output_item.get('type', None),
                              "filename": output_item.get("filename", ""),
                              "subfolder": output_item.get("subfolder", ""),
                              "node_id": node_id
                          })
                      elif isinstance(output_item, str):
                          parsed_outputs.append({
                              "outputType": 'text',
                              'text': output_item,
                              "node_id": node_id
                          })
          result['outputs'] = parsed_outputs
          return result
      except:
          return None

    def save_generation_history(self, app_id: str, prompt_id: str, result_data: dict):
        """保存生成历史到 history.json"""
        app_dir = APP_DATA_DIR / app_id
        history_file = app_dir / "history.json"
        logger.info(f"Saving generation history for app {app_id}, prompt {prompt_id}")
        # 确保应用目录存在
        app_dir.mkdir(parents=True, exist_ok=True)

        # 读取现有历史
        history = []
        if history_file.exists():
            try:
                with open(history_file, 'r', encoding='utf-8') as f:
                    history = json.load(f)
            except Exception as e:
                logger.error(f"Error reading history file: {e}")
                history = []

        # 添加新记录
        history_entry = {
            "id": prompt_id,
            "timestamp": datetime.now().isoformat(),
            "result": result_data
        }

        history.append(history_entry)

        # 保存历史
        try:
            with open(history_file, 'w', encoding='utf-8') as f:
                json.dump(history, f, ensure_ascii=False, indent=2)
            logger.info(f"Saved generation history for app {app_id}, prompt {prompt_id}")
        except Exception as e:
            logger.error(f"Error saving history: {e}")
    def _check_single_task_status(self, prompt_id: str):
        """检查单个任务状态"""
        queue_status = self.get_queue_status()
        running = queue_status.get('queue_running', [])
        pending = queue_status.get('queue_pending', [])

        if prompt_id in running:
            # 检查执行进度
            progress_data = self.get_progress(prompt_id)
            if progress_data:
                return {
                    'event': 'progress',
                    'data': {
                        'promptId': prompt_id,
                        'status': 'running',
                        'elapsedTime': self.elapsed_time,
                        **progress_data
                    }
                }
            else:
                return {
                    'event': 'progress',
                    'data': {
                        'promptId': prompt_id,
                        'status': 'running',
                        'elapsedTime': self.elapsed_time
                    }
                }
        elif prompt_id in pending:
            return {
                'event': 'progress',
                'data': {
                    'promptId': prompt_id,
                    'status': 'pending',
                    'elapsedTime': self.elapsed_time
                }
            }
        else:
            # 检查是否完成
            result_data = self.get_history(prompt_id)
            if result_data is not None:
                self.save_generation_history(self.app_id, prompt_id, result_data)
                return {
                    'event': 'complete',
                    'data': {
                        'status': 'completed',
                        'promptId': prompt_id,
                        'result': result_data,
                        'isFinished': len(self.prompt_ids) == 1
                    }
                }
            else:
                return {
                    'event': 'sseError',
                    'data': {
                        'promptId': prompt_id,
                        'errorCode': 'interrupt',
                        'errorMessage': f'任务{prompt_id}已中止'
                    }
                }

# 全局任务轮询管理器
task_pollers: dict[str, TaskPoller] = {}

sse_clients: dict[str, list[EventSourceResponse] ] = {}