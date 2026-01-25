class EASYCOMFYUI:
    def __init__(self):
        pass

    @classmethod
    def INPUT_TYPES(s):
        return {
            "required": {
            },
        }

    RETURN_TYPES = ("EasyComfyUI")
    FUNCTION = "easyComfyUI"
    # CATEGORY = '🅓 diSty/Flow'
    def flow(self):
        return "EasyComfyUI"
    
NODE_CLASS_MAPPINGS = {
    "EasyComfyUI": EASYCOMFYUI
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "EasyComfyUI": "EasyComfyUI"
}