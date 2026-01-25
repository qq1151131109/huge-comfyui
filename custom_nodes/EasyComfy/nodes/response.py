from aiohttp import web
from dataclasses import dataclass
from typing import Any, Optional
import traceback

from .utils import API_PREFIX


# ============ 响应类 ============

@dataclass
class APIResponse(web.StreamResponse):
    """API 响应"""
    success: bool = True
    data: Any = None
    code: int = 200
    errorCode: str = None
    errorMessage: str = None
    
    def to_dict(self):
        result = {
            'success': self.success,
        }
        if self.success and self.data is not None:
            result['result'] = self.data
        else:
          if self.errorMessage is not None:
              result['errorMessage'] = self.errorMessage
          if self.errorCode is not None:
              result['errorCode'] = self.errorCode
        return result

def success(data: Any = None) -> APIResponse:
    """成功响应"""
    return APIResponse(True, data)

def error(code: int = 400, errorMessage: str = 'error', errorCode: str = 'Unknown') -> APIResponse:
    """错误响应"""
    return APIResponse(False, None, code, errorCode, errorMessage)

# ============ 中间件 ============

@web.middleware
async def response_middleware(request, handler):
    """统一响应格式中间件"""
    if request.path.startswith(API_PREFIX):
      try:
          # 已经是 Response 对象
          response = await handler(request)
          if isinstance(response, dict):
            return web.json_response({
                'success': True,
                'result': response
            })
          
          # APIResponse 对象
          if isinstance(response, APIResponse):
            return web.json_response(
                response.to_dict(),
                status=response.code
            )
          
          # 普通数据，包装成功响应
          return response
          
      except Exception as e:
          return web.json_response({
              'success': False,
              'errorCode': 'InvalidError',
              'errorMessage': str(e),
          }, status=400)
    else:
      return await handler(request)
        