import os
import sys
from .workflow_transform_api import *

# Add the directory to Python path
sys.path.append(os.path.dirname(__file__))

WEB_DIRECTORY = "./web"

NODE_CLASS_MAPPINGS = {}
NODE_DISPLAY_NAME_MAPPINGS = {}

__all__ = ['NODE_CLASS_MAPPINGS', 'NODE_DISPLAY_NAME_MAPPINGS']

print("[MultiGPU] Loaded Multi-GPU nodes.")
